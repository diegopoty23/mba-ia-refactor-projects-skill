# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

Configure um segredo persistente antes de subir em produção:

```bash
set SECRET_KEY=um-valor-longo-e-aleatorio
set CORS_ORIGINS=http://localhost:3000
python app.py
```

O serviço SMTP permanece desligado por padrão. Ele só será utilizado se `SMTP_HOST`, `SMTP_USER` e `SMTP_PASSWORD` forem fornecidos por ambiente.

## Testes

```bash
python -m unittest -v test_app.py
```
