import os
import secrets


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "0").lower() in {"1", "true", "yes"}
    DATABASE = os.environ.get("DATABASE_PATH", "loja.db")
