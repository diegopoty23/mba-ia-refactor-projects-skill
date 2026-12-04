# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.
O driver SQLite requer Node.js `>=20.17.0`.

Exemplos de requisições estão em `api.http`.

O relatório financeiro e a exclusão de usuários exigem `Authorization: Bearer <ADMIN_API_TOKEN>`. Configure `ADMIN_API_TOKEN` no ambiente antes de iniciar; sem essa configuração, esses endpoints respondem com `503`. O checkout permanece público.
Usuários com matrículas não podem ser excluídos; a API responde com `409` para preservar a integridade dos dados.

Para usar `api.http`, disponibilize `ADMIN_API_TOKEN` no ambiente do VS Code/REST Client; o arquivo lê o valor do processo e não contém um token versionado.

Execute os testes com `npm test`.

O `package.json` fixa overrides transitivos para manter `qs` e `tar` em versões sem advisories identificados pelo `npm audit`.
