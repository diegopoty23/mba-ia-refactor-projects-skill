# Auditoria Arquitetural - task-manager-api

## 1. Identificação e escopo

- Projeto: `task-manager-api`
- Identificador: `audit-project-3`
- Linguagem/runtime: Python; o projeto não fixa versão do Python.
- Framework: Flask 3.0.0.
- Extensão ORM: Flask-SQLAlchemy 3.1.1.
- Outras dependências declaradas: Flask-CORS 4.0.0, Marshmallow 3.20.1, Requests 2.31.0 e python-dotenv 1.0.0.
- Persistência: SQLite (`sqlite:///tasks.db`) via SQLAlchemy.
- Ponto de entrada: `app.py`.
- Inicialização documentada: `pip install -r requirements.txt`, `python seed.py`, `python app.py` (`README.md:5-12`).
- Testes: não foram encontrados arquivos de teste ou configuração de teste na estrutura inspecionada.
- Escopo executado: Fases 1 e 2. Não houve instalação de dependências, execução da aplicação/testes ou alteração de arquivos da aplicação.

## 2. Resumo executivo

O projeto já tem diretórios de `models`, `routes`, `services` e `utils`, além de Blueprints e SQLAlchemy. Contudo, várias rotas concentram validação, regras de negócio, acesso ao ORM e serialização. O serviço de notificação existe, mas não foi encontrado uso dele nas rotas examinadas.

Findings registrados:

- 4 HIGH: hashing de senha inadequado, exposição do hash de senha nas respostas, autenticação/autorização ineficazes (inclusive papel enviado pelo cliente) e configuração de produção insegura.
- 5 MEDIUM: APIs legadas/deprecated, consultas N+1, responsabilidade excessiva nas rotas, erros em filtros de entrada inválidos e credenciais SMTP hardcoded cuja validade não foi confirmada.
- 2 LOW: imports/helpers sem uso observado e duplicação da regra de cálculo de atraso.

Não foi encontrada evidência de concatenação manual de valores em SQL: os filtros ORM vistos usam expressões SQLAlchemy. A ausência de SQL Injection não foi testada dinamicamente e não equivale a uma garantia geral.

## 3. Stack e organização atual

### Dependências declaradas

| Dependência | Versão |
|---|---|
| Flask | 3.0.0 |
| Flask-SQLAlchemy | 3.1.1 |
| Flask-CORS | 4.0.0 |
| Marshmallow | 3.20.1 |
| Requests | 2.31.0 |
| python-dotenv | 1.0.0 |

As versões são lidas de `requirements.txt:1-6`. Não existe lockfile Python no escopo inspecionado; a versão efetivamente resolvida de dependências transitivas, incluindo SQLAlchemy, não pode ser confirmada sem instalação. A versão de Python e as ferramentas de lint/testes também não são fixadas/declaradas.

### Estrutura

- `app.py`: configura Flask, SQLite, chave secreta, CORS, inicializa SQLAlchemy, registra Blueprints e inicia o servidor.
- `database.py`: cria a instância compartilhada de `SQLAlchemy`.
- `models/`: modelos `User`, `Task` e `Category`, com serialização e alguns métodos de domínio.
- `routes/`: Blueprints de tarefas, usuários e relatórios/categorias; contêm operações ORM, validações e respostas HTTP.
- `services/notification_service.py`: envio SMTP e lista de notificações em memória.
- `utils/helpers.py`: validações, datas, formatação e transformação de dados.
- `seed.py`: limpa tabelas e insere usuários, categorias e tarefas de exemplo.
- `README.md`: descreve a execução e o seed.

## 4. Arquitetura e fluxo de execução

```text
python app.py
  -> instancia e configura Flask
  -> inicializa CORS e SQLAlchemy
  -> registra Blueprints de tasks, users e reports
  -> db.create_all() no contexto da aplicação
  -> inicia servidor de desenvolvimento na porta 5000

Requisição
  -> função de rota (validação + regra + ORM + serialização)
  -> model/SQLAlchemy -> SQLite
  -> jsonify
```

Rotas observadas:

| Blueprint | Operações principais |
|---|---|
| Tasks | CRUD de tarefas, busca e estatísticas (`routes/task_routes.py`) |
| Users | CRUD de usuários, tarefas por usuário e login (`routes/user_routes.py`) |
| Reports | resumo, produtividade por usuário e CRUD/listagem de categorias (`routes/report_routes.py`) |
| App | `/health` e `/` (`app.py`) |

Os modelos e Blueprints fornecem uma base parcial para MVC, mas não há controllers/services para a maior parte dos casos de uso; as funções de rota acessam os modelos e a sessão ORM diretamente.

## 5. Verificação de APIs deprecated/legadas

### API de consulta SQLAlchemy

O código usa `Model.query` repetidamente e `Query.get()` em `routes/task_routes.py`, `routes/user_routes.py` e `routes/report_routes.py`. A documentação do Flask-SQLAlchemy 3.1.x classifica `Model.query`/`session.query` como interface legada e recomenda `db.session.execute(db.select(...))`; a API de identidade equivalente é `Session.get()`/`db.session.get()`.

Referências oficiais consultadas:

- [Flask-SQLAlchemy 3.1.x — Modifying and Querying Data](https://flask-sqlalchemy.palletsprojects.com/en/stable/queries/)
- [SQLAlchemy 2.0 — Legacy Query API](https://docs.sqlalchemy.org/en/20/orm/queryguide/query.html)

Como `requirements.txt` fixa Flask-SQLAlchemy, mas não fixa a dependência transitiva SQLAlchemy diretamente e não há lockfile, a versão exata efetiva não foi confirmada. O uso da interface é comprovado; o impacto de compatibilidade precisa ser avaliado contra o ambiente resolvido.

### `datetime.utcnow()`

O código chama `datetime.utcnow()` em vários modelos, rotas e helpers. A API está deprecated desde Python 3.12; a versão Python do projeto não está definida, portanto a aplicabilidade do aviso depende do runtime. A documentação recomenda um instante UTC timezone-aware, por exemplo `datetime.now(timezone.utc)`.

Referência oficial: [Python — datetime.utcnow()](https://docs.python.org/3/library/datetime.html#datetime.datetime.utcnow)

### Outras APIs

Não foi confirmada outra API deprecated nos arquivos analisados. Não foram executados testes ou a aplicação para coletar avisos de runtime.

## 6. Findings

### P3-01 — Hash de senha usando MD5 simples

- Severidade: HIGH
- Antipattern: AP-05 Senhas armazenadas de forma insegura
- Arquivo e linhas: `models/user.py:27-32`; senhas de exemplo em `seed.py:13-25`
- Evidência: `set_password` salva `hashlib.md5(pwd.encode()).hexdigest()` e `check_password` compara o mesmo MD5 sem salt ou fator de custo. O seed usa senhas curtas como valores de demonstração.
- Impacto: MD5 simples é inadequado para armazenamento de senhas; uma cópia do banco permite ataques offline rápidos contra as credenciais.
- Recomendação: adotar algoritmo próprio para senhas, com salt e custo adequado; planejar migração das contas existentes e política de senha compatível.
- Confiança: Confirmado pela implementação; comprometimento do banco ou uso do seed em ambiente real não foi verificado.

### P3-02 — Hash da senha incluído em respostas da API

- Severidade: HIGH
- Antipattern: AP-02 Exposição de dados sensíveis
- Arquivo e linhas: `models/user.py:16-24`; chamadas em `routes/user_routes.py:33-40`, `routes/user_routes.py:81-86`, `routes/user_routes.py:128-129`, `routes/user_routes.py:207-212`
- Evidência: `User.to_dict()` inclui a propriedade `password`. Esse método é usado para respostas de leitura de usuário, criação, atualização e login.
- Impacto: hash de credencial é entregue ao cliente em vários fluxos. Com MD5 sem salt, sua exposição aumenta substancialmente a possibilidade de recuperar senhas reutilizadas.
- Recomendação: separar serialização pública da representação interna e omitir senha/hash de todas as respostas.
- Confiança: Confirmado estaticamente; respostas não foram exercitadas em runtime nesta auditoria.

### P3-03 — Login emite token previsível e rotas não demonstram autorização

- Severidade: HIGH
- Antipattern: AP-04 Ausência de autenticação e autorização
- Arquivos e linhas: `routes/user_routes.py:42-75`, `routes/user_routes.py:92-122`, `routes/user_routes.py:185-214`; registro dos Blueprints em `app.py:15-20`
- Evidência: o login retorna o literal `fake-jwt-token-` concatenado ao ID (`user_routes.py:207-212`), sem assinatura ou validação de token visível. As rotas de alteração/leitura não verificam identidade ou permissões. A criação e atualização de usuário aceitam `role` enviado pelo corpo da requisição (`user_routes.py:51-73`, `user_routes.py:119-122`).
- Impacto: se acessível sem controles externos, um cliente pode solicitar leitura/alteração de recursos e atribuir papel `admin`; a string retornada não fornece prova criptográfica de identidade.
- Recomendação: definir e aplicar autenticação/autorização server-side por endpoint e recurso; não confiar em `role` fornecido pelo cliente; remover o token fictício e cobrir cenários permitido/negado.
- Confiança: mecanismos não encontrados no código do projeto; controles em proxy/infraestrutura externa não foram examinados e não são descartados.

### P3-04 — Chave secreta fixa, debug habilitado e servidor em todas as interfaces

- Severidade: HIGH
- Antipattern: AP-03 Segredos hardcoded / AP-11 Configuração insegura
- Arquivo e linhas: `app.py:11-15`, `app.py:31-34`
- Evidência: `SECRET_KEY` é literal no código; `app.run` define `debug=True` e `host='0.0.0.0'`.
- Impacto: a chave pode ser conhecida por quem acessa o repositório; o debugger de desenvolvimento fica habilitado e a aplicação escuta em todas as interfaces. A alcançabilidade e as proteções do ambiente de execução não são conhecidas.
- Recomendação: externalizar a chave, desabilitar debug fora de desenvolvimento e deixar a exposição de rede sob configuração apropriada de implantação.
- Confiança: configuração no código confirmada; exploração e exposição pública dependem do ambiente.

### P3-05 — Interface ORM legada e `datetime.utcnow()` deprecated conforme o runtime

- Severidade: MEDIUM
- Antipattern: AP-12 APIs deprecated/legadas
- Arquivos e linhas: `routes/task_routes.py:42-51`, `67`, `117`, `122`, `158`, `188`, `195`, `227`; `routes/user_routes.py:29`, `94`, `136`, `155`; `routes/report_routes.py:105`, `192`, `213`; uso de `datetime.utcnow()` em `models/task.py:14-16`, `models/user.py:14`, `models/category.py:11`, `routes/task_routes.py:31`, `routes/report_routes.py:35-45`, `utils/helpers.py:38` e `services/notification_service.py:33`
- Evidência: chamadas `Model.query.get()` e o estilo `Model.query` usam a interface ORM legada. Chamadas a `datetime.utcnow()` dependem de Python 3.12+ para disparar a depreciação registrada na documentação.
- Impacto: aviso e custo de migração futura; incompatibilidade efetiva depende da versão transitiva de SQLAlchemy e do Python empregados.
- Recomendação: confirmar versões resolvidas; migrar gradualmente para `db.session.get()`/`db.select()` e, quando aplicável, timestamps UTC timezone-aware.
- Confiança: uso confirmado; aviso de `datetime.utcnow()` condicionado a Python >=3.12. Não houve validação de runtime.

### P3-06 — Consultas N+1 e materialização integral de registros

- Severidade: MEDIUM
- Antipattern: AP-09 Consultas N+1
- Arquivos e linhas: `routes/task_routes.py:14-53`; `routes/report_routes.py:53-62`, `routes/report_routes.py:159-164`
- Evidência: a listagem carrega todas as tasks e, para cada item, busca user e category individualmente. O resumo busca tarefas novamente dentro do loop de usuários; a listagem de categorias conta tasks com uma consulta por categoria.
- Impacto: número de consultas e volume em memória aumentam com tarefas, usuários e categorias, degradando latência conforme os dados crescem.
- Recomendação: usar eager loading, JOINs/agregações e paginação quando compatíveis com o contrato; medir consultas e tempos com volume representativo.
- Confiança: padrão de consultas confirmado; impacto quantitativo depende do volume e precisa de medição.

### P3-07 — Rotas concentram validação, regras de aplicação, ORM e apresentação

- Severidade: MEDIUM
- Antipattern: AP-06 God Module / AP-07 Mistura de responsabilidades
- Arquivos e linhas: `routes/task_routes.py:11-63`, `routes/task_routes.py:85-154`, `routes/task_routes.py:156-223`, `routes/report_routes.py:12-101`, `routes/user_routes.py:42-90`
- Evidência: handlers fazem validação detalhada, consulta e mutação de modelos, regras (atraso/estatísticas) e montagem manual das respostas. `services/notification_service.py` existe, mas não foi encontrado seu uso nos arquivos de rota.
- Impacto: controllers HTTP ficam extensos e acoplados à sessão ORM, dificultando testes unitários de regras e reutilização; há lógica de domínio espalhada.
- Recomendação: manter Blueprints como routes, reduzir handlers a coordenação, extrair casos de uso para services, encapsular consultas complexas quando necessário e usar serializers/schemas para respostas.
- Confiança: confirmado estaticamente; teste de dificuldade de manutenção é qualitativo.

### P3-08 — Parâmetros inválidos podem causar erro 500 nas rotas de busca/atualização

- Severidade: MEDIUM
- Antipattern: validação de entrada e tratamento de erro inadequados
- Arquivos e linhas: `routes/task_routes.py:240-271`, em especial conversões em `:258` e `:261`; `routes/report_routes.py:190-208`
- Evidência: busca converte `priority` e `user_id` diretamente para `int` sem capturar `ValueError`. A atualização de categoria usa `data` retornado por `request.get_json()` e testa chaves sem primeiro validar se é objeto (`report_routes.py:196-201`).
- Impacto: entradas malformadas podem produzir erro 500 em vez de resposta de validação controlada; teste de cliente recebe falha não intencional.
- Recomendação: validar formato/tipo antes das conversões e normalizar respostas de erro sem ocultar falhas internas.
- Confiança: caminhos de conversão confirmados; respostas exatas em execução não foram testadas.

### P3-09 — Imports e utilitários sem uso observado

- Severidade: LOW
- Antipattern: código morto / manutenção
- Arquivos e linhas: `app.py:7`; `routes/task_routes.py:7-8`; `routes/user_routes.py:5`; `routes/report_routes.py:1`, `routes/report_routes.py:7-8`; `utils/helpers.py:3-7`
- Evidência: imports como `os`, `sys`, `json`, `time`, `hashlib`, `math` e `request` não têm uso observado nos respectivos módulos; `format_date` e `calculate_percentage` são importadas em `report_routes.py`, mas não chamadas no trecho analisado.
- Impacto: ruído e dependências aparentes que dificultam entender o uso real dos módulos.
- Recomendação: confirmar com ferramenta estática e remover imports/funções comprovadamente sem consumidor durante uma etapa autorizada.
- Confiança: confirmado por busca estática no projeto; extensões externas não foram examinadas.

### P3-10 — Regra de atraso e serialização de task repetidas em rotas/model

- Severidade: LOW
- Antipattern: AP-08 Código duplicado
- Arquivos e linhas: `models/task.py:23-58`; `routes/task_routes.py:16-59`, `routes/task_routes.py:69-82`, `routes/task_routes.py:281-297`; `routes/user_routes.py:161-182`; `routes/report_routes.py:33-43`, `routes/report_routes.py:119-135`
- Evidência: serialização de task e cálculo de overdue são repetidos em mais de um endpoint, com estruturas semelhantes e decisões sobre estados concluídos/cancelados repetidas.
- Impacto: alterações em regras de saída ou atraso podem divergir entre endpoints.
- Recomendação: reutilizar serializador e regra de domínio comum, preservando exatamente os campos e contratos de cada endpoint.
- Confiança: repetição confirmada.

### P3-11 — Credenciais SMTP definidas literalmente no serviço

- Severidade: MEDIUM
- Antipattern: AP-03 Segredos hardcoded
- Arquivo e linhas: `services/notification_service.py:7-10`
- Evidência: host, usuário e senha SMTP são atribuídos como literais na inicialização do serviço. O serviço de notificação não foi encontrado conectado às rotas ou ao ponto de entrada analisados.
- Impacto: se as credenciais forem válidas, qualquer pessoa com acesso ao código pode reutilizá-las; a validade e o alcance da conta não foram verificados, e o serviço parece não estar integrado ao fluxo da aplicação.
- Recomendação: confirmar se os valores são placeholders; se forem credenciais reais, revogá-las e usar configuração segura externa. Só integrar o serviço após definir comportamento e tratamento de falhas.
- Confiança: literais confirmados; validade, permissões e uso em produção dependem de validação externa.

## 7. Proposta de organização MVC compatível

O projeto tem uma base que permite evolução incremental, sem introduzir dependências novas:

```text
task-manager-api/
├── app.py
├── config.py
├── database.py
├── routes/
│   ├── task_routes.py
│   ├── user_routes.py
│   └── report_routes.py
├── controllers/
│   ├── task_controller.py
│   ├── user_controller.py
│   └── report_controller.py
├── services/
│   ├── task_service.py
│   ├── user_service.py
│   ├── report_service.py
│   └── notification_service.py
├── repositories/
│   ├── task_repository.py
│   ├── user_repository.py
│   └── category_repository.py
├── models/
├── schemas/
└── tests/
```

- Routes/Blueprints: paths, métodos e middleware.
- Controllers: tradução HTTP, validação de fronteira e status/respostas.
- Services: regras de tarefa, usuário, relatórios e notificações.
- Repositories: consultas e persistência apenas quando a complexidade justificar.
- Models: entidades e invariantes de domínio.
- Schemas: representação JSON explícita, especialmente para excluir hashes/credenciais.
- `app.py`: factory/configuração da aplicação; execução do servidor separada para facilitar testes.

Fluxo:

```text
Blueprint -> Controller -> Service -> Repository/SQLAlchemy -> Model
                        -> Schema/JSON -> resposta HTTP
```

## 8. Plano de refatoração priorizado

1. Corrigir armazenamento e exposição de senhas; preservar migração das contas existentes.
2. Definir autenticação/autorização e restringir mudanças de papel; substituir token fictício.
3. Externalizar segredo e credenciais SMTP; tornar debug/configuração dependentes do ambiente.
4. Introduzir testes para login, autorização e serializers antes de dividir módulos.
5. Migrar APIs legadas/deprecated após confirmar versões Python/SQLAlchemy realmente resolvidas.
6. Otimizar consultas N+1 e definir paginação sem alterar silenciosamente contratos.
7. Extrair validações/regras das rotas para serviços e unificar serialização/cálculo de atraso.
8. Centralizar validação de parâmetros e tratamento de erros.
9. Limpar imports e utilitários sem uso após confirmação estática.

## 9. Riscos de regressão e estratégia de validação

Fluxos prioritários para teste antes/depois:

- CRUD de tasks, estados, prioridades, tags, datas e relações com usuários/categorias.
- Busca por texto, status, prioridade e usuário, incluindo parâmetros inválidos.
- Criação, atualização e exclusão de usuários; papéis e estado ativo.
- Login válido, inválido e usuário inativo; confirmar que hash/token não é exposto nem aceito como autenticação.
- Resumo global, relatório por usuário e contagem de tasks por categoria.
- Envio/notificação e comportamento quando SMTP falha, caso o serviço passe a ser conectado.
- Migração do hashing de senha e compatibilidade de contas existentes.
- Contratos HTTP: métodos, caminhos, status e formatos JSON.
- Inicialização de fábrica, criação de banco e execução do seed.

Comandos documentados no projeto são `python seed.py` e `python app.py`; a instalação indicada é `pip install -r requirements.txt`. Não foram executados nesta auditoria. Não há comando de testes declarado.

## 10. Limitações

- Auditoria estática; aplicação e testes não foram executados.
- Nenhuma dependência foi instalada.
- Versão de Python e versão transitiva efetiva de SQLAlchemy não são fixadas por lockfile.
- Não foram examinados proxy, autenticação de infraestrutura, política de CORS fora da aplicação, armazenamento de logs ou implantação.
- Não foi executado scan de CVEs; não há finding de CVE afirmado.
- Relacionamentos, impacto de consultas e respostas a entradas malformadas não foram medidos em runtime.
- A ausência de arquivos de teste foi observada na estrutura listada; não comprova ausência de testes externos ao repositório.

## 11. Gate de aprovação

As Fases 1 e 2 estão concluídas e o relatório foi salvo na raiz do repositório. Nenhum arquivo da aplicação foi alterado. A Fase 3 não foi iniciada e depende de autorização explícita do usuário.

## 12. Resultado da Fase 3

### Arquivos criados ou modificados

- Criados: `task-manager-api/config.py`, `task-manager-api/auth.py`, `task-manager-api/schemas.py`, `task-manager-api/controllers/{task,user,report}_controller.py`, `task-manager-api/repositories/{task,user,category}_repository.py`, `task-manager-api/services/{task,user,report,category}_service.py` e `task-manager-api/test_app.py`.
- Modificados: `app.py`, `seed.py`, `README.md`, os três Blueprints em `routes/`, os modelos `models/user.py`, `models/task.py` e `models/category.py`, e `services/notification_service.py`.
- Atualizado por esta seção: `reports/audit-project-3.md`.

### Correções aplicadas

| Finding | Resultado |
|---|---|
| P3-01/P3-02 | Senhas agora usam hash de senha do Werkzeug com migração automática de hashes MD5 legados no login. `to_dict()`/schemas públicos não incluem senha. |
| P3-03 | Login emite token assinado com `itsdangerous`; mutações de usuários/tarefas exigem Bearer token, alterações administrativas exigem papel admin e relatórios de usuário respeitam identidade ou admin. |
| P3-04 | Chave removida do código e obtida por `SECRET_KEY`; debug é desativado por padrão e o servidor usa `127.0.0.1` por padrão. CORS usa origens configuráveis. |
| P3-05 | Consultas legadas foram substituídas por `db.session.get()`/`select()` nas novas repositories. |
| P3-06 | Listagens de tarefas usam `joinedload`; categorias usam agregação com JOIN em vez de uma consulta por categoria. |
| P3-07 | Blueprints tornam-se Routes; Controllers coordenam HTTP; Services concentram casos de uso; Repositories centralizam SQLAlchemy; Schemas controlam saída JSON. |
| P3-08 | Conversões de busca, datas e prioridades são validadas e retornam 400 em vez de propagar erro interno. |
| P3-09 | Imports sem uso foram removidos nos módulos refatorados e utilitários não usados não são chamados pelas rotas. |
| P3-10 | Serialização de tarefas, usuários e cálculo de atraso foram centralizados em `schemas.py`. |
| P3-11 | Credenciais SMTP foram removidas do código e agora vêm de ambiente. O serviço não envia nem inicia conexão sem host, usuário e senha configurados. |

### Arquitetura antes e depois

- Antes: `app.py` concentrava fábrica/configuração/servidor; handlers das Routes faziam validação, ORM, regras e serialização.
- Depois: Application Factory em `app.py`, Blueprints em `routes/`, tradução HTTP em `controllers/`, regras em `services/`, persistência em `repositories/`, entidades em `models/` e saída em `schemas.py`.

### Comandos e resultados executados

| Validação | Resultado |
|---|---|
| `python -m pip install -r requirements.txt` | Dependências declaradas instaladas; houve incompatibilidade transitiva secundária com `langchain-community` no ambiente global, fora deste projeto. |
| `python -m compileall -q .` | Aprovado. |
| `python -m unittest -v test_app.py` | 11 testes aprovados em 1 execução. |
| `python seed.py` | Aprovado; preservados 3 usuários, 4 categorias e 10 tasks de demonstração. |
| Inicialização `python app.py` com `SECRET_KEY` configurado | Aprovada em `127.0.0.1:5000`. |
| `/health`, `/`, `/users`, `/tasks`, `/reports/summary` e `/login` | Verificados via HTTP; `/health=200`, login válido com dados seed=200, 3 usuários e 10 tasks encontrados. |
| Mutação sem autenticação | Verificada como `401`. |
| `/tasks/search?priority=abc` | Verificada como `400`. |
| Contrato sem exposição de senha | Verificado nos testes e em `/users` com resposta real: nenhuma propriedade `password` foi exposta. |

### Limitações

- Não foi executado scan de CVEs.
- Não foi feita medição quantitativa de consultas SQL antes/depois.
- Não foram inventadas credenciais reais nem realizadas chamadas SMTP.
- Tokens são assinados com `itsdangerous`, mas não substituem integração com um sistema externo de identidade caso o projeto venha a exigir revogação distribuída.
