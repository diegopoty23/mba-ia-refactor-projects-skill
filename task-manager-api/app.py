from datetime import datetime
import os
import secrets

from flask import Flask, jsonify
from flask_cors import CORS

from config import Config, DevelopmentConfig, TestConfig
from database import db
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from routes.report_routes import report_bp
from services.task_service import ValidationError, NotFoundError


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(DevelopmentConfig)
    if config:
        app.config.from_object(config)

    secret_key = app.config.get("SECRET_KEY")
    if not secret_key:
        if app.config.get("TESTING"):
            secret_key = "test-secret-key"
        else:
            secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        if app.config.get("DEBUG"):
            secret_key = secrets.token_hex(32)
        else:
            secret_key = secrets.token_hex(32)
    app.config["SECRET_KEY"] = secret_key

    CORS(app, origins=[origin.strip() for origin in app.config["CORS_ORIGINS"].split(",")])
    db.init_app(app)
    app.register_blueprint(task_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)

    @app.route("/health")
    def health():
        return {"status": "ok", "timestamp": str(datetime.now())}

    @app.route("/")
    def index():
        return {"message": "Task Manager API", "version": "1.0"}

    @app.errorhandler(ValidationError)
    def handle_validation(error):
        return jsonify({"error": error.message}), error.status_code

    @app.errorhandler(NotFoundError)
    def handle_not_found(error):
        return jsonify({"error": error.message}), error.status_code

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        app.logger.exception("Erro não esperado", exc_info=error)
        return jsonify({"error": "Erro interno"}), 500

    with app.app_context():
        db.create_all()
    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        debug=app.config["DEBUG"],
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
    )
