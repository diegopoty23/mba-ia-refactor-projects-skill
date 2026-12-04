# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://localhost:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Configuração

- `DATABASE_PATH`: caminho do arquivo SQLite. Padrão: `loja.db`.
- `SECRET_KEY`: chave da aplicação. Quando ausente, é gerada para o processo atual.
- `FLASK_DEBUG`: habilita debug apenas quando definido como `1`, `true` ou `yes`.
- `ADMIN_TOKEN`: token exigido pelos endpoints `/admin/reset-db` e `/admin/query`. Quando ausente, é gerado para o processo atual.

Os endpoints administrativos recebem o token no header `X-Admin-Token`. `/admin/query` aceita somente consultas `SELECT` em tabelas permitidas.
