# Auditoria Arquitetural - code-smells-project

## 1. Identificação

- Projeto: `code-smells-project`
- Identificador do relatório: `audit-project-1`
- Stack: Python, Flask 3.1.1, Flask-CORS 5.0.1, SQLite via `sqlite3`
- Ponto de entrada: `app.py`
- Persistência: banco SQLite `loja.db`
- Estado da análise: Fase 2 concluída; nenhuma alteração de código, configuração ou dependência foi realizada

## 2. Resumo executivo

A aplicação possui uma API Flask funcionalmente organizada em arquivos separados, mas ainda concentra regras HTTP, SQL, regras de negócio e configuração em módulos monolíticos ou em pontos públicos. Foram confirmados:

- Três problemas CRITICAL relacionados à execução arbitrária de SQL, ao armazenamento/exposição de credenciais e ao uso de segredos fixos.
- Três problemas HIGH relacionados a SQL Injection, ausência de autenticação/autorização demonstrável e integridade transacional.
- Três problemas MEDIUM relacionados a consultas ineficientes, acoplamento arquitetural e tratamento de erros.
- Dois problemas LOW relacionados a duplicação/qualidade local e imports não utilizados.

A auditoria estática não confirmou APIs deprecated. Não há testes ou configuração de testes no projeto.

## 2.1. Confiança dos riscos

### Riscos confirmados pela análise estática

- SQL construído por concatenação no módulo de persistência.
- Senhas persistidas e comparadas em texto puro.
- Secret key fixa no código-fonte.
- Endpoint que aceita e executa SQL livre.
- Endpoints administrativos registrados sem proteção visível nos arquivos analisados.
- Saúde da API expõe configuração interna.
- Criação de pedidos realiza operações relacionadas sem um bloco transacional explícito no código analisado.
- Consultas de pedidos executam consultas adicionais dentro de loops.
- Responsabilidades de HTTP, regras de negócio e persistência estão misturadas.
- Validações duplicadas e imports não utilizados.

### Riscos que dependem de validação dinâmica ou externa

- Alcance efetivo dos endpoints administrativos pela rede.
- Explorabilidade real das vulnerabilidades de SQL Injection e execução de SQL livre.
- Impacto real de falhas intermediárias na criação de pedidos.
- Presença de autenticação, autorização ou filtragem em infraestrutura externa não incluída no repositório.
- Disponibilidade real do `SECRET_KEY` em sessões ou em variáveis de ambiente.
- Volume operacional necessário para transformar consultas repetidas em degradação mensurável.
- Mensagens de erro expostas ao consumidor final em todas as configurações.

## 3. Arquitetura atual

```text
Cliente
  -> app.py (configuração, rotas, endpoints)
  -> controllers.py (HTTP, validação e regras)
  -> models.py (SQL e regras de domínio)
  -> database.py (conexão SQLite global)
  -> loja.db
```

Pontos principais:

- `app.py` define a aplicação, rotas públicas e endpoints administrativos.
- `controllers.py` recebe requisições Flask, valida entradas, contém regras de negócio e monta respostas JSON.
- `models.py` executa SQL, calcula totais/descontos e transforma registros em estruturas de resposta.
- `database.py` cria e popula o banco, mantendo uma conexão global.

Não foi encontrada separação clara de routes, services, repositories e serializers.

## 4. Findings

### P1-01

- Severidade: CRITICAL
- Antipattern: Execução arbitrária de SQL / AP-04 Ausência de autenticação e autorização
- Arquivo e linhas: `app.py:59-76`
- Evidência: o endpoint `/admin/query` recebe `dados["sql"]` do cliente e passa o valor diretamente a `cursor.execute(query)`, sem autorização visível ou validação da instrução.
- Impacto: um cliente pode executar SQL arbitrário no banco, sujeito à exposição da rede, inclusive DELETE, UPDATE, alteração de dados ou consultas a outras tabelas SQLite disponíveis.
- Recomendação: remover o endpoint ou restringi-lo a um ambiente administrativo autenticado e autorizado; permitir apenas operações pré-definidas; nunca concatenar nem aceitar SQL livre.
- Confiança: Risco confirmado no código; a explorabilidade efetiva e o alcance pela rede dependem de validação dinâmica e da infraestrutura externa.

### P1-02

- Severidade: CRITICAL
- Antipattern: AP-05 Senhas armazenadas de forma insegura
- Arquivo e linhas: `database.py:27-31`, `database.py:74-84`; `models.py:109-110`, `models.py:126-129`
- Evidência: usuários são criados com `senha TEXT`; dados iniciais incluem senhas literais; login compara diretamente `email` e `senha` em SQL concatenação; criação persiste a senha recebida em texto puro.
- Impacto: comprometimento imediato de todas as contas caso o banco seja divulgado, inspeção local seja possível ou um backup seja obtido.
- Recomendação: armazenar hashes resistentes a ataque de senhas (Argon2id, bcrypt ou PBKDF2), migrar usuários existentes e comparar por meio da API segura do algoritmo escolhido. Não retornar campos de senha.
- Confiança: Confirmado.

### P1-03

- Severidade: CRITICAL
- Antipattern: AP-03 Segredos hardcoded
- Arquivo e linhas: `app.py:7-8`; `database.py:73-78`; `controllers.py:264-290`
- Evidência: `SECRET_KEY` é fixa no código, credenciais iniciais são literais e o health check expõe `secret_key`, além de marcar debug como verdadeiro.
- Impacto: a chave pode ser previsível e reutilizada em vários ambientes; credenciais padrão e informações operacionais ficam acessíveis.
- Recomendação: carregar segredo e ambiente por variáveis ou gerenciador de segredos, remover credenciais padrão de código, desabilitar diagnóstico detalhado em produção e não devolver o secret no health check.
- Confiança: Valores fixos confirmados no código; a utilização efetiva da chave em sessões e o impacto operacional exigem validação da configuração dinâmica.

### P1-04

- Severidade: HIGH
- Antipattern: AP-01 SQL Injection
- Arquivo e linhas: `models.py:28`, `models.py:47-50`, `models.py:57-61`, `models.py:68`, `models.py:109-110`, `models.py:126-129`, `models.py:140`, `models.py:149-152`, `models.py:164-166`, `models.py:279-281`, `models.py:289-299`
- Evidência: comandos SQL são construídos por concatenação/interpolação de valores provenientes de parâmetros ou requisições, incluindo busca por email/senha, criação/atualização de produtos, IDs de pedidos e filtro textual.
- Impacto: valores maliciosos podem alterar consultas, acessar ou modificar dados não autorizados e quebrar a integridade da persistência.
- Recomendação: substituir todas as concatenações por parâmetros vinculados `cursor.execute("...", (valor,))`; validar IDs numéricos e filtros; aplicar allowlist a categorias e status.
- Confiança: Vulnerabilidade de implementação confirmada; testes dinâmicos devem determinar quais entradas alteram resultados ou permitem operações não autorizadas.

### P1-05

- Severidade: HIGH
- Antipattern: AP-04 Ausência de autenticação e autorização
- Arquivo e linhas: `app.py:47-57`, `app.py:59-76`; `app.py:11-30`
- Evidência: reset do banco e execução de SQL estão registrados como POST públicos, sem middleware, decorador ou verificação de usuário/papel. Não há mecanismos visíveis de autenticação nas rotas de usuários, pedidos ou status.
- Impacto: caso os endpoints sejam acessíveis diretamente e não haja proteção em infraestrutura externa, qualquer cliente pode resetar dados ou tentar executar operações administrativas; os endpoints de alteração também podem ficar sem controle efetivo.
- Recomendação: remover ou proteger os endpoints administrativos, implementar autenticação compatível e autorização por papel/recurso, e testar acesso permitido e negado.
- Confiança: Confirmado que não foi identificada proteção nos arquivos analisados; não é possível afirmar que não existe proteção externa, como proxy, rede ou outro componente fora do repositório.

### P1-06

- Severidade: HIGH
- Antipattern: AP-10 Tratamento inadequado de erros e transações
- Arquivo e linhas: `models.py:133-169`
- Evidência: criação de pedido valida produtos e estoque, cria o pedido, cria itens e atualiza estoque em várias operações, mas não usa transação explícita, rollback ou validação de atomicidade no código da função.
- Impacto: falha parcial pode deixar pedido sem itens, estoque inconsistente ou registros órfãos.
- Recomendação: encapsular a operação em uma única transação SQLite, realizar rollback em exceções e testar falhas em etapas intermediárias.
- Confiança: Ausência de transação explícita confirmada pelo código; consequências de falhas específicas dependem de testes dinâmicos.

### P1-07

- Severidade: MEDIUM
- Antipattern: AP-09 Consultas N+1 e AP-08 Duplicação
- Arquivo e linhas: `models.py:171-201`, `models.py:203-233`
- Evidência: cada pedido executa uma consulta para seus itens e, dentro da iteração dos itens, uma consulta adicional pelo nome do produto. Há lógica quase idêntica em `get_pedidos_usuario` e `get_todos_pedidos`.
- Impacto: custo cresce proporcionalmente ao número de pedidos e itens; duplicação aumenta risco de divergência.
- Recomendação: utilizar joins/agregações ou uma única consulta por conjunto de pedidos, centralizar a montagem dos pedidos e pagar o custo apenas após medir o volume.
- Confiança: Estrutura e repetição das consultas confirmadas; a degradação mensurável depende de volume real e validação dinâmica.

### P1-08

- Severidade: MEDIUM
- Antipattern: AP-06 God Module / AP-07 Mistura de responsabilidades
- Arquivo e linhas: `controllers.py:5-264`; `models.py:4-312`; `app.py:5-88`
- Evidência: `controllers.py` acumula validação HTTP e regras de domínio; `models.py` concentra SQL, cálculo de pedidos, desconto e relatórios; `app.py` concentra inicialização, configuração e rotas administrativas.
- Impacto: alterações simples precisam atravessar várias responsabilidades, testes isolados são difíceis e o acoplamento ao Flask/SQLite torna a evolução mais arriscada.
- Recomendação: separar routes, controllers, services, repositories e serializers conforme a proposta MVC incremental desta auditoria.
- Confiança: Confirmado.

### P1-09

- Severidade: MEDIUM
- Antipattern: AP-10 Tratamento inadequado de erros
- Arquivo e linhas: `controllers.py:10-12`, `controllers.py:60-61`, `controllers.py:218-219`, `controllers.py:291`; `app.py:69-76`
- Evidência: vários blocos capturam `Exception`, expõem `str(e)` ou registram detalhes sem contexto padronizado. Não há tratamento central de erros.
- Impacto: mensagens podem revelar detalhes internos e respostas/estado podem variar entre endpoints.
- Recomendação: centralizar exceções por tipo, preservar mensagens públicas controladas e registrar detalhes internos sem expor segredos.
- Confiança: Construção e captura das exceções confirmadas; exposição efetiva ao cliente deve ser validada com respostas reais.

### P1-10

- Severidade: LOW
- Antipattern: AP-08 Código duplicado
- Arquivo e linhas: `controllers.py:24-61`, `controllers.py:64-94`
- Evidência: validações de preço, estoque e campos obrigatórios são repetidas entre criação e atualização de produtos.
- Impacto: regras podem divergir e exigem atualização em dois locais.
- Recomendação: centralizar validação de produto em uma função ou serviço compartilhado.
- Confiança: Confirmado.

### P1-11

- Severidade: LOW
- Antipattern: código morto / manutenção
- Arquivo e linhas: `database.py:2`; `models.py:2`
- Evidência: `os` em `database.py` e `sqlite3` em `models.py` são importados, mas não há uso observado desses símbolos.
- Impacto: baixa; mantém ruído e pode ocultar intenção ou dependências residuais.
- Recomendação: remover imports não utilizados após confirmar a análise estática e executar testes/compilação.
- Confiança: Confirmado por inspeção estática.

## 5. APIs deprecated ou obsoletas

Não foi confirmada nenhuma API deprecated pelos arquivos analisados. A dependência Flask está fixada em 3.1.1 e Flask-CORS em 5.0.1, mas não foram executadas validações de instalação, avisos de runtime ou consulta à documentação oficial da versão no escopo desta análise. Portanto, este item permanece como limitação, não como finding.

## 6. Proposta de arquitetura MVC

Estrutura incremental compatível com Flask:

```text
code-smells-project/
├── app.py
├── config.py
├── routes/
│   ├── produto_routes.py
│   ├── usuario_routes.py
│   ├── pedido_routes.py
│   └── admin_routes.py
├── controllers/
│   ├── produto_controller.py
│   ├── usuario_controller.py
│   ├── pedido_controller.py
│   └── relatorio_controller.py
├── services/
│   ├── produto_service.py
│   ├── usuario_service.py
│   ├── pedido_service.py
│   └── relatorio_service.py
├── repositories/
│   ├── produto_repository.py
│   ├── usuario_repository.py
│   └── pedido_repository.py
├── schemas/
│   └── resposta_schema.py
├── database/
│   └── connection.py
└── tests/
```

Responsabilidades:

- Routes: registrar Blueprints e endpoints.
- Controllers: validar aspecto HTTP básico e produzir respostas.
- Services: concentrar regras de produto, usuário, pedido e relatório.
- Repositories: parametrizar SQL e encapsular persistência.
- Schemas/serializers: controlar dados públicos.
- Database: gerenciar conexão e ciclo de vida do SQLite.
- Admin: isolar rotas críticas e exigir autenticação/autorização.

O fluxo solicitado não exige novas dependências:

```text
Blueprint/Route -> Controller -> Service -> Repository -> SQLite
                         |
                         v
                 Schema/Serializer
                         |
                         v
                      JSON
```

## 7. Plano de refatoração priorizado

1. P1-01/P1-05/P1-03: remover ou proteger endpoints administrativos e configurar segredos por ambiente.
2. P1-04: parametrizar todas as consultas SQL e validar filtros/IDs.
3. P1-02: migrar senhas para hashing seguro e remover exposição de senha.
4. P1-06: tornar criação de pedido transacional.
5. P1-07/P1-09: reduzir consultas e centralizar tratamento de erros.
6. P1-08: separar routes, controllers, services, repositories e schemas.
7. P1-10/P1-11: centralizar validações e remover imports não usados.

### Decisão funcional pendente sobre administração

A remoção ou proteção dos endpoints `/admin/reset-db` e `/admin/query` é uma decisão funcional, não uma correção cujo efeito possa ser presumido. Antes da implementação na Fase 3, deve ser validado:

- Se algum cliente ou processo depende desses endpoints.
- Se o reset deve continuar disponível apenas em ambiente de desenvolvimento/teste.
- Se `/admin/query` deve ser removido integralmente ou substituído por operações administrativas específicas.
- Quem são os usuários autorizados e como a autenticação/autorização será integrada.
- Qual comportamento esperado deve prevalecer em produção.

Essa decisão deve preservar os contratos aprovados e não deve ser aplicada automaticamente a partir deste relatório.

## 8. Riscos de regressão e testes necessários

Principais riscos:

- Alteração acidental de formato ou códigos HTTP.
- Diferente comportamento em entradas inválidas.
- Perda ou inconsistência de produtos, usuários, pedidos e itens.
- Mudança de regras de estoque e status.
- Migração inadequada de senhas existentes.
- Falha de inicialização ao mover arquivos ou introduzir fábrica da aplicação.

Antes da refatoração, testar ou criar cobertura mínima para:

- CRUD de produtos e busca.
- Criação, leitura e atualização de usuários.
- Login válido e inválido.
- Criação de pedido válido, produto inexistente e estoque insuficiente.
- Atualização de status.
- Relatório de vendas e ticket médio.
- Health check.
- Acesso a reset/query quando essa decisão tiver sido aprovada.
- SQL malicioso em entradas textuais.
- Rollback de pedido quando uma etapa falhar.

## 9. Estratégia de validação pós-refatoração

- Estabelecer baseline estático e, se possível, executar `python app.py`.
- Executar `python -m compileall .`.
- Criar ou executar testes do Flask somente após serem adicionados pela fase autorizada.
- Validar os endpoints principais com dados válidos e inválidos.
- Validar consultas parametrizadas com entradas adversas.
- Verificar proteção administrativa.
- Confirmar migração de senhas e ausência de senha em respostas.
- Comparar códigos HTTP e payloads antes/depois.
- Validar rollback de pedidos em falhas simuladas.
- Verificar integridade das quatro tabelas após operações CRUD.

## 10. Limitações da análise

- Não foram executadas a aplicação ou testes, pois a Fase 2 exigia análise sem instalação ou inicialização.
- Não há arquivos de testes no projeto.
- Não foi possível validar depreciações com avisos de runtime ou documentação oficial da versão.
- A presença de proteção externa, como proxy/reverse proxy, não pode ser confirmada pelo repositório.
- Não foram medidas consultas ou volumes reais de dados.
- Os resultados não substituem testes dinâmicos de segurança.

## 11. Resultados da Fase 3

### Arquivos criados

- `config.py`
- `routes.py`
- `services.py`
- `schemas.py`
- `tests.py`
- `reports/audit-project-1.md`

### Arquivos modificados

- `app.py`
- `database.py`
- `models.py`
- `repositories.py`
- `controllers.py`
- `README.md`

### Arquivos removidos

Nenhum arquivo anterior foi removido: `controllers.py`, `models.py` e `database.py` foram reorganizados e mantidos como módulos da nova arquitetura.

### Findings tratados

| Finding | Resultado |
|---|---|
| P1-01 | Corrigido parcialmente: `/admin/query` foi limitado a consultas SELECT em tabelas permitidas e protegido por token administrativo. |
| P1-02 | Corrigido: senhas novas são armazenadas com PBKDF2-HMAC-SHA256; usuários existentes em texto puro são migrados na inicialização. |
| P1-03 | Corrigido: segredo e token administrativo podem ser configurados por ambiente; debug não é habilitado por padrão; health check não expõe segredo. |
| P1-04 | Corrigido: consultas controladas por parâmetros vinculados; os filtros dinâmicos usam parâmetros SQLite. |
| P1-05 | Corrigido parcialmente: endpoints administrativos exigem `X-Admin-Token`. Demais endpoints continuam sem autenticação por ausência de um mecanismo de identidade aprovado no projeto. |
| P1-06 | Corrigido: criação de pedidos usa transação SQLite e valida estoque antes das gravações. |
| P1-07 | Corrigido: pedidos são montados com uma consulta adicional conjunta via `JOIN`, evitando consultas por cada item. |
| P1-08 | Corrigido: aplicação separada em rotas, controllers, services, repositories, schemas, models e database. |
| P1-09 | Corrigido parcialmente: respostas deixam de expor exceções internas e o app possui handler central para erros não tratados. |
| P1-10 | Corrigido: validação de produtos centralizada em `ProdutoService`. |
| P1-11 | Corrigido: imports não utilizados foram removidos dos módulos refatorados. |

### Validações executadas

- `python -m compileall -q .`: aprovada.
- `python tests.py`: 7 testes executados e aprovados.
- Inicialização: aprovada com `python app.py`; debug desabilitado por padrão.
- `GET /health`: HTTP 200; sem exposição de `secret_key`.
- `GET /produtos`: HTTP 200; 10 produtos retornados.
- `POST /login`: HTTP 200 com credenciais do usuário inicial.
- `POST /admin/reset-db` sem token: HTTP 401.
- Testes com banco temporário: CRUD básico, busca, login, pedidos, estoque, proteção administrativa e prevenção de consulta arbitrária passaram.

### Limitações

- Não foi criada autenticação/autorização para todas as operações da API além dos endpoints administrativos, por não haver mecanismo de identidade aprovado e sem introduzir dependência nova.
- O reset administrativo continua como funcionalidade disponível somente com token; sua integração com clientes externos não foi validada.
- Não foram realizados testes de carga para medir a melhoria das consultas.
- Não foi executada validação de implantação em servidor WSGI ou proxy externo.
