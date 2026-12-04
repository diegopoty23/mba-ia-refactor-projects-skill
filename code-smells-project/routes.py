import re

from flask import Blueprint, jsonify, request, current_app

import controllers
from database import get_db


api = Blueprint("api", __name__)
admin = Blueprint("admin", __name__, url_prefix="/admin")


def require_admin_token():
    provided = request.headers.get("X-Admin-Token", "")
    expected = current_app.config["ADMIN_TOKEN"]
    if not provided or provided != expected:
        return jsonify({"erro": "Não autorizado"}), 401
    return None


api.add_url_rule("/produtos", "listar_produtos", controllers.listar_produtos, methods=["GET"])
api.add_url_rule("/produtos/busca", "buscar_produtos", controllers.buscar_produtos, methods=["GET"])
api.add_url_rule("/produtos/<int:produto_id>", "buscar_produto", controllers.buscar_produto, methods=["GET"])
api.add_url_rule("/produtos", "criar_produto", controllers.criar_produto, methods=["POST"])
api.add_url_rule("/produtos/<int:produto_id>", "atualizar_produto", controllers.atualizar_produto, methods=["PUT"])
api.add_url_rule("/produtos/<int:produto_id>", "deletar_produto", controllers.deletar_produto, methods=["DELETE"])

api.add_url_rule("/usuarios", "listar_usuarios", controllers.listar_usuarios, methods=["GET"])
api.add_url_rule("/usuarios/<int:usuario_id>", "buscar_usuario", controllers.buscar_usuario, methods=["GET"])
api.add_url_rule("/usuarios", "criar_usuario", controllers.criar_usuario, methods=["POST"])
api.add_url_rule("/login", "login", controllers.login, methods=["POST"])

api.add_url_rule("/pedidos", "criar_pedido", controllers.criar_pedido, methods=["POST"])
api.add_url_rule("/pedidos", "listar_todos_pedidos", controllers.listar_todos_pedidos, methods=["GET"])
api.add_url_rule("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario", controllers.listar_pedidos_usuario, methods=["GET"])
api.add_url_rule("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido", controllers.atualizar_status_pedido, methods=["PUT"])
api.add_url_rule("/relatorios/vendas", "relatorio_vendas", controllers.relatorio_vendas, methods=["GET"])
api.add_url_rule("/health", "health_check", controllers.health_check, methods=["GET"])


@api.route("/")
def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": "1.0.0",
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


@admin.route("/reset-db", methods=["POST"])
def reset_database():
    unauthorized = require_admin_token()
    if unauthorized:
        return unauthorized
    db = get_db(current_app.config["DATABASE"])
    cursor = db.cursor()
    with db:
        cursor.execute("DELETE FROM itens_pedido")
        cursor.execute("DELETE FROM pedidos")
        cursor.execute("DELETE FROM produtos")
        cursor.execute("DELETE FROM usuarios")
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


@admin.route("/query", methods=["POST"])
def executar_query():
    unauthorized = require_admin_token()
    if unauthorized:
        return unauthorized
    dados = request.get_json(silent=True) or {}
    query = dados.get("sql", "").strip()
    if not query:
        return jsonify({"erro": "Query não informada"}), 400
    if not re.match(r"^SELECT\b", query, re.IGNORECASE):
        return jsonify({"erro": "Somente consultas SELECT são permitidas"}), 400
    if ";" in query:
        return jsonify({"erro": "Consulta composta não permitida"}), 400
    tables = set(re.findall(r"\b(?:FROM|JOIN)\s+([A-Za-z_][A-Za-z0-9_]*)", query, re.IGNORECASE))
    allowed = {"produtos", "usuarios", "pedidos", "itens_pedido"}
    if not tables or not tables.issubset(allowed):
        return jsonify({"erro": "Tabela não permitida"}), 400
    db = get_db(current_app.config["DATABASE"])
    try:
        rows = db.execute(query).fetchall()
        return jsonify({"dados": [dict(row) for row in rows], "sucesso": True}), 200
    except Exception:
        return jsonify({"erro": "Consulta inválida"}), 400
