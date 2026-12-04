# Auditoria Arquitetural - ecommerce-api-legacy

## 1. Identificação e escopo

- Projeto: `ecommerce-api-legacy`
- Identificador: `audit-project-2`
- Linguagem/runtime: JavaScript em Node.js; versão mínima ou faixa de Node.js não declarada no `package.json`.
- Framework: Express declarado como `^4.18.2`; o lockfile fixa `4.22.1`.
- Persistência: SQLite em memória, usando `sqlite3` declarado como `^5.1.6`; o lockfile fixa `5.1.7`.
- Entrada: `src/app.js`.
- Instalação/execução documentadas: `npm install` e `npm start` em `ecommerce-api-legacy/README.md:5-12`.
- Testes: não foi encontrado arquivo de teste nem script de teste em `package.json:6-11`.
- Escopo executado: Fase 1 e Fase 2. Nenhum arquivo da aplicação foi alterado; dependências não foram instaladas; aplicação e testes não foram executados.

## 2. Resumo executivo

O projeto é uma API pequena em Express que coloca inicialização, esquema SQLite, dados seed e três endpoints dentro de `AppManager`. A aplicação não tem camadas MVC explícitas.

Findings registrados:

- 4 HIGH: armazenamento fraco de senha, credenciais em código, exposição de dados sensíveis nos logs e ausência de proteção local visível nos endpoints financeiros/administrativos.
- 6 MEDIUM: checkout sem transação explícita, consultas N+1 no relatório, ausência de integridade referencial, tratamento que pode retornar sucesso após falha, concentração de responsabilidades e dependências transitivas deprecated.
- 2 LOW: valores/imports sem uso e cache write-only sem política de expiração.
- Dependências: o lockfile contém várias dependências marcadas como deprecated. Não foi confirmado uso de API deprecated nos métodos Express ou sqlite3 chamados pelo código.

As evidências de código e metadados do lockfile são confirmadas estaticamente. A validade de credenciais, a exposição por rede/logs, o impacto em produção e a presença de controles externos precisam de validação dinâmica ou operacional.

## 3. Stack, dependências e estrutura atual

### Dependências

| Dependência | Manifesto | Lockfile |
|---|---|---|
| Express | `^4.18.2` (`package.json:9-11`) | `4.22.1` (`package-lock.json:641-644`) |
| sqlite3 | `^5.1.6` (`package.json:9-11`) | `5.1.7` (`package-lock.json:2021-2030`) |

O lockfile usa `lockfileVersion: 3` (`package-lock.json:4`). Não há campo `engines` no manifesto para fixar a versão de Node.js. O `package-lock.json` contém faixas `engines` de dependências, mas isso não define a versão Node suportada pelo projeto.

### Arquivos observados

- `src/app.js`: instancia Express e `AppManager`, habilita parsing JSON, inicializa o banco, registra rotas e inicia o servidor.
- `src/AppManager.js`: cria o banco e dados iniciais; implementa checkout, relatório financeiro e exclusão de usuários.
- `src/utils.js`: configuração, cache em memória, função de transformação de senha e valores de receita.
- `package.json` e `package-lock.json`: dependências e comando de inicialização.
- `README.md`: instruções de execução e descrição do SQLite em memória com seeds.
- `api.http`: exemplos de checkout, relatório e exclusão de usuário.

## 4. Arquitetura e fluxo de execução

Arquitetura observada: aplicação procedural/monolítica de módulo, com alguma parametrização SQL, mas sem separação de routes, controllers, services, repositories ou models de domínio.

```text
Node inicia src/app.js
  -> instancia Express e AppManager
  -> AppManager cria SQLite :memory: e executa schema/seeds
  -> AppManager registra handlers HTTP
  -> Express recebe /api/checkout, /api/admin/financial-report ou /api/users/:id
  -> handlers executam regras, SQL e resposta diretamente
```

Rotas encontradas:

| Método | Caminho | Responsabilidade |
|---|---|---|
| POST | `/api/checkout` | Busca curso, cria usuário se necessário, processa pagamento simulado, grava matrícula/pagamento/log e responde |
| GET | `/api/admin/financial-report` | Agrega cursos, matrículas, alunos e pagamentos |
| DELETE | `/api/users/:id` | Remove usuário |

O SQLite usa `:memory:` (`src/AppManager.js:5-8`), portanto o estado é volátil e reinicia com o processo. A API recebe JSON (`src/app.js:5-6`) e escuta a porta configurada em `src/utils.js:1-7`, iniciando o servidor diretamente no módulo de entrada (`src/app.js:12-14`).

## 5. Verificação de APIs deprecated e dependências obsoletas

### APIs de aplicação

Não foi encontrada chamada que possa ser afirmada como deprecated com base no código e documentação consultada:

- Express 4.x documenta os padrões usados como `express()`, `app.use`, `app.get/post/delete` e `app.listen`.
- A referência de API do `node-sqlite3` documenta `Database`, `serialize`, `run`, `get` e `all` como APIs disponíveis.
- Fontes consultadas: [Express 4.x API](https://expressjs.com/en/4x/api.html) e [node-sqlite3 API](https://github.com/TryGhost/node-sqlite3/wiki/API).

O repositório upstream de `node-sqlite3` aparece arquivado desde 1º de julho de 2026 na página consultada. Isso é um sinal de manutenção/ecossistema a validar para decisões futuras, não prova de que as APIs atualmente chamadas estejam deprecated.

### Dependências deprecated no lockfile

O lockfile marca explicitamente pacotes transitivos como deprecated, entre eles:

- `glob@7.2.3`, com aviso de versões antigas e vulnerabilidades já corrigidas em versões atuais (`package-lock.json:827-841`);
- `inflight@1.0.6`, com aviso de pacote não suportado e vazamento de memória (`package-lock.json:1074-1084`);
- `npmlog@6.0.2` e `gauge@4.0.4`, marcados como não suportados (`package-lock.json:763-779`, `1478-1493`);
- `prebuild-install@7.1.3`, marcado como não mantido (`package-lock.json:1569-1583`);
- `rimraf@3.0.2` e `tar@6.2.1`, marcados como versões antigas não suportadas; o aviso de `tar` menciona vulnerabilidades em versões antigas (`package-lock.json:1718-1726`, `2113-2127`);
- `@npmcli/move-file@1.1.2` e `are-we-there-yet@3.0.1`, também marcados como deprecated (`package-lock.json:33-45`, `160-173`).

Esses registros não demonstram por si só uma vulnerabilidade explorável na aplicação. Não foi executado `npm audit`, nem identificados/adjudicados CVEs específicos. A cadeia inclui dependências opcionais de compilação/instalação do sqlite3 (`package-lock.json:2021-2036` e `1437-1458`).

## 6. Findings

### P2-01 — Armazenamento de senha com transformação fraca e previsível

- Severidade: HIGH
- Antipattern: AP-05 Senhas armazenadas de forma insegura
- Arquivos e linhas: `src/utils.js:17-23`; `src/AppManager.js:66-71`; seed em `src/AppManager.js:18`
- Evidência: `badCrypto` converte a senha para Base64, repete apenas os dois primeiros caracteres 10.000 vezes e retorna somente os primeiros 10 caracteres. Senhas novas são persistidas como esse valor; se `pwd` estiver ausente, usa a senha fixa `"123456"`. O seed contém uma senha literal.
- Impacto: o resultado não é hash de senha resistente a quebra e possui baixíssima entropia; a senha padrão pode ser previsível. Uma cópia do banco facilita recuperação ou adivinhação de credenciais.
- Recomendação: substituir por um algoritmo apropriado para senhas, com salt único e custo adequado; rejeitar senha ausente em vez de assumir padrão; planejar migração das contas sem armazenar senha em claro.
- Confiança: transformação e fallback confirmados no código; exposição do banco e uso efetivo do seed em ambiente real precisam validação operacional.

### P2-02 — Segredos e credenciais fixos na configuração

- Severidade: HIGH
- Antipattern: AP-03 Segredos e credenciais hardcoded
- Arquivos e linhas: `src/utils.js:1-7`
- Evidência: configuração contém campos `dbUser`, `dbPass`, `paymentGatewayKey` e `smtpUser` definidos como literais no código.
- Impacto: caso algum valor seja real ou reutilizado, sua divulgação pelo repositório permite abuso de serviço ou acesso indevido. A implementação não lê configuração por ambiente.
- Recomendação: verificar e rotacionar valores que sejam reais; carregar segredos necessários de ambiente/secret manager e manter apenas exemplos sem credenciais no código.
- Confiança: valores fixos confirmados; validade, permissões e utilização fora do trecho examinado não foram verificadas.

### P2-03 — Número de cartão e chave do gateway escritos em logs

- Severidade: HIGH
- Antipattern: AP-02 Exposição de dados sensíveis
- Arquivo e linhas: `src/AppManager.js:33-46`
- Evidência: o número de cartão recebido em `req.body.card` é armazenado em `cc` e interpolado integralmente em `console.log`; a mesma linha inclui `config.paymentGatewayKey`.
- Impacto: logs de processo podem reter dados de pagamento e credenciais; acesso ou exportação dos logs pode expor dados sensíveis. Não há mascaramento ou integração comprovada com gateway no código.
- Recomendação: nunca registrar PAN ou segredo; mascarar/omitir dados de pagamento e usar logging estruturado com campos permitidos e retenção controlada.
- Confiança: chamada de log e conteúdo interpolado confirmados; destino, retenção e acessos aos logs dependem da implantação.

### P2-04 — Endpoints sensíveis sem autenticação/autorização visível no projeto

- Severidade: HIGH
- Antipattern: AP-04 Ausência de autenticação e autorização
- Arquivos e linhas: `src/app.js:5-10`; `src/AppManager.js:80-81`, `src/AppManager.js:131-136`
- Evidência: o app registra apenas `express.json()` como middleware e liga os handlers diretamente. O relatório financeiro e a exclusão por ID não verificam identidade, papel, propriedade do recurso ou token.
- Impacto: se esses handlers estiverem alcançáveis e não houver controle em infraestrutura externa, informações financeiras/alunos podem ser consultadas e usuários removidos sem autorização.
- Recomendação: validar a política funcional e proteger os endpoints com autenticação e autorização server-side adequadas; separar a autorização de curso/usuário por operação; criar testes para permitido e negado.
- Confiança: proteção não identificada nos arquivos do projeto; não se afirma ausência de controles externos como proxy, gateway ou restrição de rede.

### P2-05 — Checkout grava matrícula, pagamento e auditoria sem transação explícita

- Severidade: MEDIUM
- Antipattern: AP-10 Tratamento inadequado de transações
- Arquivo e linhas: `src/AppManager.js:48-63`
- Evidência: após status `PAID`, a aplicação executa inserções sequenciais em `enrollments`, `payments` e `audit_logs`; não há `BEGIN`, `COMMIT` ou `ROLLBACK` que torne a operação atômica.
- Impacto: uma falha depois da primeira gravação pode deixar matrícula sem pagamento ou estado incompleto; o cliente pode receber erro apesar de gravação parcial.
- Recomendação: definir a atomicidade desejada e encapsular gravações relacionadas em transação SQLite, com rollback em falhas e testes de falha entre etapas. Efeitos externos de gateway, se introduzidos, exigem estratégia própria.
- Confiança: ausência de transação explícita confirmada; a ocorrência e o impacto de uma falha parcial exigem teste dinâmico.

### P2-06 — Consultas N+1 no relatório financeiro

- Severidade: MEDIUM
- Antipattern: AP-09 Consultas N+1
- Arquivo e linhas: `src/AppManager.js:83-127`
- Evidência: o relatório consulta cursos, faz uma consulta de matrículas por curso e, para cada matrícula, executa consultas separadas para usuário e pagamento (`:92`, `:104`, `:106`).
- Impacto: quantidade de consultas cresce com cursos e matrículas, aumentando latência e carga conforme os dados crescem.
- Recomendação: consolidar com JOIN/agregação ou consultas por lote; preservar regras de receita e composição da resposta; medir número de consultas e tempos com volume representativo.
- Confiança: padrão de consultas confirmado; degradação mensurável depende dos volumes e ambiente.

### P2-07 — Exclusão deixa relações órfãs e schema não declara integridade referencial

- Severidade: MEDIUM
- Antipattern: AP-10 Integridade de dados
- Arquivo e linhas: `src/AppManager.js:12-16`, `src/AppManager.js:131-135`
- Evidência: tabelas `enrollments` e `payments` declaram IDs relacionados como colunas comuns, sem `FOREIGN KEY`; a rota remove somente de `users`. A mensagem de resposta afirma que matrículas e pagamentos ficam “sujos no banco”.
- Impacto: registros associados ao usuário podem permanecer sem usuário correspondente, comprometendo relatórios e consistência dos dados.
- Recomendação: definir comportamento funcional de exclusão (soft delete, restrição, cascade ou limpeza transacional), declarar constraints coerentes e migrar/testar os dados existentes sem perda inesperada.
- Confiança: ausência de constraints e comportamento da rota confirmados; impacto em dados persistentes é limitado pelo uso atual de SQLite em memória, mas permanece relevante durante a execução e para eventual persistência futura.

### P2-08 — Exclusão pode responder sucesso mesmo quando o SQL falha

- Severidade: MEDIUM
- Antipattern: AP-10 Tratamento inadequado de erros
- Arquivo e linhas: `src/AppManager.js:131-136`
- Evidência: o callback de `db.run` recebe `err`, mas não o verifica e sempre envia a mensagem “Usuário deletado...”. Também não confirma se alguma linha foi afetada.
- Impacto: falhas de persistência podem ser apresentadas ao cliente como sucesso, dificultando recuperação e reconciliação.
- Recomendação: tratar o erro, retornar status/mensagem apropriados e verificar `this.changes` para distinguir usuário removido de ID inexistente.
- Confiança: fluxo de resposta confirmado por inspeção; ocorrência de erro requer teste dinâmico.

### P2-09 — AppManager concentra inicialização, persistência, HTTP e regras de negócio

- Severidade: MEDIUM
- Antipattern: AP-06 God Module / AP-07 Mistura de responsabilidades
- Arquivos e linhas: `src/AppManager.js:4-25`, `src/AppManager.js:28-78`, `src/AppManager.js:80-138`; inicialização em `src/app.js:5-13`
- Evidência: a mesma classe cria conexão e schema, popula seeds, registra as rotas, trata requisições, executa SQL, aplica regra de pagamento e monta respostas HTTP.
- Impacto: lógica fica acoplada ao Express e sqlite3, difícil de testar isoladamente; mudanças em regra, persistência ou API disputam o mesmo módulo.
- Recomendação: separar incrementalmente rotas/controllers, serviços de checkout/relatório, repositórios SQLite, modelos e serialização JSON; manter a aplicação Express e a inicialização do servidor separadas.
- Confiança: confirmado.

### P2-10 — Dependências transitivas marcadas como deprecated ou não suportadas

- Severidade: MEDIUM
- Antipattern: AP-12 Uso de dependências obsoletas
- Arquivo e linhas: `package-lock.json:33-45`, `160-173`, `763-779`, `827-841`, `1074-1084`, `1437-1458`, `1478-1493`, `1569-1583`, `1718-1726`, `2021-2036`, `2113-2127`
- Evidência: metadados do lockfile marcam `@npmcli/move-file`, `are-we-there-yet`, `gauge`, `glob`, `inflight`, `npmlog`, `prebuild-install`, `rimraf` e `tar` como deprecated/não suportados. Parte deles pertence a dependências de instalação/build de `sqlite3`.
- Impacto: manutenção e compatibilidade futuras podem ser prejudicadas; avisos do lock mencionam problemas para versões antigas de alguns pacotes. A auditoria não determinou CVEs aplicáveis nem exploração pelo runtime da API.
- Recomendação: avaliar atualização compatível da cadeia de `sqlite3`, revisar advisories com `npm audit` em ambiente autorizado e executar testes de build/runtime antes de trocar dependências.
- Confiança: depreciações registradas no lockfile confirmadas; vulnerabilidade aplicável e exposição efetiva não determinadas. Não foi executado `npm audit`.
- Resultado da Fase 3: a cadeia foi atualizada após validação com Node.js 24.14.0 e testes; `npm audit --omit=dev` terminou sem vulnerabilidades. `prebuild-install@7.1.3` ainda emite aviso de pacote não mantido durante a instalação.

### P2-11 — Configuração e exportações sem uso observado

- Severidade: LOW
- Antipattern: código morto / manutenção
- Arquivos e linhas: `src/AppManager.js:2`; `src/utils.js:1-10`, `src/utils.js:25`
- Evidência: `totalRevenue` é importado em `AppManager.js` mas não utilizado. `dbUser`, `dbPass`, `smtpUser` e `totalRevenue` são declarados/exportados, sem uso observado nos demais arquivos do projeto.
- Impacto: configuração sem função torna ambíguo o desenho de integrações e aumenta ruído de manutenção.
- Recomendação: confirmar o escopo dos consumidores e remover ou implementar o uso somente após decisão funcional; não interpretar os campos como serviços realmente configurados.
- Confiança: ausência de referências confirmada no conjunto de arquivos encontrado.

### P2-12 — Cache global write-only e sem política de limite/expiração

- Severidade: LOW
- Antipattern: estado global / risco de consumo de memória
- Arquivos e linhas: `src/utils.js:9-15`, `src/utils.js:25`; uso em `src/AppManager.js:57-60`
- Evidência: cada checkout bem-sucedido grava em objeto global uma chave `last_checkout_<userId>`; não há leitura, expiração ou limite observados nos arquivos do projeto.
- Impacto: estado não é utilizado para responder a funcionalidade observada e fica retido enquanto o processo vive; o crescimento real depende de quantos usuários únicos fazem checkout.
- Recomendação: confirmar se existe consumidor fora do projeto; caso contrário, remover a gravação ou definir uma política explícita de retenção/cache.
- Confiança: somente escrita e ausência de leitura confirmadas no escopo inspecionado; impacto de memória depende do volume.

## 7. Proposta de organização MVC incremental

Sem adicionar dependências, uma estrutura compatível com Node.js/Express e a API atual seria:

```text
ecommerce-api-legacy/
├── src/
│   ├── app.js
│   ├── server.js
│   ├── config/
│   │   └── index.js
│   ├── routes/
│   │   ├── checkout.routes.js
│   │   ├── admin.routes.js
│   │   └── users.routes.js
│   ├── controllers/
│   │   ├── checkout.controller.js
│   │   ├── report.controller.js
│   │   └── users.controller.js
│   ├── services/
│   │   ├── checkout.service.js
│   │   └── financial-report.service.js
│   ├── repositories/
│   │   ├── users.repository.js
│   │   ├── courses.repository.js
│   │   ├── enrollments.repository.js
│   │   └── payments.repository.js
│   ├── models/
│   │   ├── user.js
│   │   ├── course.js
│   │   └── enrollment.js
│   ├── views/
│   │   └── response serializers
│   └── database/
│       ├── connection.js
│       └── schema.js
└── tests/
```

Responsabilidades sugeridas:

- `routes`: declarar paths/métodos e middleware de autorização.
- `controllers`: converter requisições HTTP em chamadas de caso de uso e respostas JSON.
- `services`: coordenar checkout, regras de pagamento/matrícula e relatório.
- `repositories`: encapsular consultas e transações SQLite.
- `models`: representar entidades e invariantes do domínio.
- `views`: serializar JSON público, excluindo credenciais e dados de cartão.
- `app.js`/`server.js`: separar criação/configuração do Express da escuta da porta.

Fluxo:

```text
Express route/middleware -> Controller -> Service -> Repository -> SQLite
                                      -> Serializer/JSON -> HTTP response
```

Aplicar essa divisão progressivamente, sem renomear endpoints nem alterar formatos de resposta sem aprovação. A exclusão de usuário deve ter política funcional definida antes de decidir cascade/soft delete.

## 8. Plano de refatoração priorizado

1. **Prioridade imediata:** remover logging de cartão/chave e substituir os valores secretos por configuração; confirmar validade e rotacionar qualquer segredo real.
2. **Credenciais:** substituir `badCrypto`/senha fallback por armazenamento e validação de senha seguros, com plano para contas existentes e cobertura de login.
3. **Autorização:** definir quem pode consultar relatório e excluir usuários; introduzir proteção nos endpoints sem alterar contratos antes da decisão de produto.
4. **Integridade do checkout:** transação para operações locais relacionadas e tratamento de erros/rollback; modelar eventual gateway externo separadamente.
5. **Dados relacionados:** definir política de exclusão de usuário e constraints/migração segura.
6. **Desempenho e arquitetura:** consolidar consultas do relatório e decompor AppManager em rotas/controllers/services/repositories/models/views.
7. **Dependências:** validar advisories e estratégia para transitivos deprecated e manutenção do sqlite3, atualizando apenas após compatibilidade comprovada.
8. **Qualidade local:** decidir o destino do cache write-only e valores de configuração sem consumidores.

## 9. Riscos de regressão e estratégia de validação

Antes/depois da refatoração, preservar e testar:

- POST `/api/checkout`: curso ativo/inexistente, usuário novo/existente, pagamento aprovado/recusado, campos ausentes e senha ausente.
- Atomicidade: provocar falha ao gravar pagamento e auditoria; verificar matrículas/pagamentos e resposta.
- GET `/api/admin/financial-report`: sem dados, cursos sem matrícula, várias matrículas, pagamentos PAID/DENIED e erros do banco.
- DELETE `/api/users/:id`: ID existente/inexistente, erro do banco e política escolhida para matrículas/pagamentos.
- Controles de autenticação/autorização: sem credencial, papel insuficiente, recurso próprio/terceiro conforme decisão de produto.
- Logs: confirmar que PAN e secrets não aparecem.
- Contratos HTTP: methods, paths, status codes e payloads demonstrados em `api.http`.
- Banco: integridade das relações e efeitos de transação.
- Dependências: executar auditoria de dependências e testes de instalação/build em ambiente autorizado.

Nenhum teste ou inicialização foi executado nesta auditoria, por escopo; não há script de teste declarado. A validação de runtime deve ocorrer na Fase 3 conforme o `validation-strategy.md`.

## 10. Limitações

- Não foram instaladas dependências, executados testes, iniciada a aplicação ou consultado o comportamento em runtime.
- Não há versão de Node.js fixada pelo projeto.
- A validade dos valores de credencial em `utils.js` não foi verificada; eles podem ser placeholders.
- A configuração de proxy, gateway, políticas de rede, armazenamento de logs e segredos não está no repositório analisado.
- O projeto usa SQLite em memória; conclusões sobre persistência após reinício ou carga de produção exigem validar se isso representa o ambiente pretendido.
- Não foi executado `npm audit`; nenhum CVE específico é afirmado neste relatório.
- O relatório não substitui testes dinâmicos nem confirmação dos requisitos de negócio para exclusão, autorização ou processamento de pagamentos.

## 11. Gate de aprovação

A Fase 3 foi autorizada e concluída. As decisões funcionais aplicadas foram: token administrativo por `ADMIN_API_TOKEN` para relatório e exclusão; impedir exclusão de usuários que possuam matrículas, respondendo HTTP 409. As rotas e métodos existentes foram preservados.

## 12. Resultados da Fase 3

### Findings corrigidos

| Finding | Resultado |
|---|---|
| P2-01 — senha fraca/fallback | Senhas de novos usuários são derivadas com `scrypt` e salt aleatório; criação sem senha não usa mais fallback. Seed não mantém senha em texto claro. |
| P2-02 — segredos hardcoded | Removidos valores de configuração sem integração real; autenticação administrativa usa `ADMIN_API_TOKEN` externo e a aplicação não inicia com um token embutido. |
| P2-03 — cartão/chave nos logs | Removido o log de cartão e chave; teste de checkout e de falha confirma ausência de PAN e token nos logs capturados. |
| P2-04 — rotas administrativas sem proteção | Relatório e exclusão exigem `Authorization: Bearer ...`; token ausente na configuração retorna 503 e credencial ausente/incorreta retorna 401. Checkout permanece público. |
| P2-05 — checkout parcial | Criação de usuário, matrícula, pagamento e log de auditoria executados em transação; falha de pagamento testada com rollback completo. |
| P2-06 — N+1 no relatório | Relatório usa consulta com `LEFT JOIN` e composição de resposta separada; contrato de saída foi testado com seed e checkout. |
| P2-07 — órfãos/integridade | Schema habilita chaves estrangeiras e `ON DELETE RESTRICT`; exclusão de usuário com matrículas retorna 409 sem remover relações. |
| P2-08 — sucesso após erro/inexistência | Erros de persistência retornam 500; ID inexistente retorna 404; exclusão com relações retorna 409. Operações verificadas por testes. |
| P2-09 — módulo monolítico | `AppManager` substituído por rotas, controllers, services, repositories, models, view/serializer, middleware e inicialização isolada. |
| P2-10 — dependências transitivas | Dependências atualizadas dentro do stack Node/Express/SQLite; `sqlite3` passou para 6.0.1, overrides corrigem `qs` e `tar`, e a auditoria final não reportou vulnerabilidades. |
| P2-11 — configuração/exports sem uso | Removida a configuração antiga, inclusive campos de banco/SMTP não integrados e valor `totalRevenue`. |
| P2-12 — cache write-only | Removido o cache global sem consumidor observado. |

### Validação executada

| Item | Resultado |
|---|---|
| Instalação limpa | `npm ci` concluído; 119 pacotes instalados. Foi exibido aviso de depreciação para `prebuild-install@7.1.3`. |
| Testes automatizados | `npm test`: 6 aprovados, 0 falhas. |
| Sintaxe JavaScript | `node --check` em 23 arquivos JavaScript: aprovado. |
| Estrutura MVC | Rotas encaminham a controllers; controllers coordenam services; repositories isolam SQL; models mantêm comportamento de domínio; serializer forma o relatório. |
| Inicialização | `node src/app.js` iniciou com token e porta definidos via ambiente. |
| Endpoints no servidor iniciado | GET `/api/admin/financial-report`: 200 e 2 cursos; sem token: 401; DELETE `/api/users/1`: 409 por matrícula existente. |
| Checkout | Sucesso 200 e payload original; curso inexistente 404; pagamento recusado 400; entrada inválida 400; falha de gravação de pagamento 500 com rollback. |
| Relatório financeiro | Resposta e agregação de receita/alunos verificadas por teste e chamada HTTP. |
| Exclusão de usuário | Usuário vinculado preservado com 409; usuário sem relação removido; ID inexistente 404; falha de SQL retorna 500. |
| Integridade | `PRAGMA foreign_key_check` sem violações; contagens relacionadas preservadas após recusa; checkout rollback não deixa registros parciais. |
| Logs sensíveis | Testes capturaram `console.log`/`console.error`; PAN e token administrativo não apareceram. Logs de erro usam apenas códigos genéricos. |
| Dependências | `npm audit --omit=dev`: 0 vulnerabilidades após atualização e overrides. |

### Arquivos criados, modificados e removidos

**Criados:**

- `src/config.js`, `src/database.js`, `src/server.js`
- `src/controllers/checkout.controller.js`, `src/controllers/financial-report.controller.js`, `src/controllers/users.controller.js`
- `src/errors/http-error.js`
- `src/middleware/admin-auth.js`, `src/middleware/error-handler.js`
- `src/models/payment.js`, `src/models/user.js`
- `src/repositories/checkout.repository.js`, `src/repositories/financial-report.repository.js`, `src/repositories/users.repository.js`
- `src/routes/admin.routes.js`, `src/routes/checkout.routes.js`, `src/routes/users.routes.js`
- `src/services/checkout.service.js`, `src/services/financial-report.service.js`, `src/services/users.service.js`
- `src/views/financial-report.view.js`
- `test/api.test.js`

**Modificados:**

- `src/app.js`
- `package.json`, `package-lock.json`
- `README.md`, `api.http`

**Removidos:**

- `src/AppManager.js`
- `src/utils.js`

### Limitações restantes

- `prebuild-install@7.1.3` continua emitindo aviso de pacote não mantido, embora `npm audit --omit=dev` reporte zero vulnerabilidades. A cadeia desse pacote pertence à instalação do driver e não foi substituída sem evidência de alternativa compatível.
- O driver `sqlite3` 6.0.1 requer Node.js >=20.17.0; essa faixa está declarada em `package.json`. O runtime validado foi Node.js 24.14.0.
- O texto de sucesso legado do endpoint DELETE foi preservado para não alterar o contrato; a redação menciona matrículas/pagamentos “sujos”, embora exclusões com matrículas agora sejam recusadas. Uma revisão textual requer aprovação de mudança no contrato.
- O checkout continua sendo uma simulação local baseada no prefixo do número de cartão; não foi introduzida integração real com gateway.
