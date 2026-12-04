from flask import Flask
from flask_cors import CORS

from config import Config
from database import close_db, get_db
from routes import api, admin


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)

    CORS(app)
    app.register_blueprint(api)
    app.register_blueprint(admin)

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Erro interno não tratado")
        return {"erro": "Erro interno"}, 500

    @app.teardown_appcontext
    def teardown_db(exception=None):
        close_db()

    get_db(app.config["DATABASE"])
    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=app.config["DEBUG"],
    )
