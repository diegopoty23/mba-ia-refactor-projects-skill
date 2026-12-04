from flask import jsonify, request

from services import (
    ProdutoService,
    UsuarioService,
    PedidoService,
    ValidationError,
    NotFoundError,
)
from schemas import produto_publico, usuario_publico
from database import get_db


def _db_path():
    from flask import current_app
    return current_app.config["DATABASE"]


def listar_produtos():
    try:
        produtos = ProdutoService(_db_path()).listar()
        return jsonify({"dados": [produto_publico(row) for row in produtos], "sucesso": True}), 200
    except Exception as error:
        return jsonify({"erro": "Erro interno"}), 500


def buscar_produto(produto_id):
    try:
        produto = ProdutoService(_db_path()).buscar(produto_id)
        return jsonify({"dados": produto_publico(produto), "sucesso": True}), 200
    except NotFoundError as error:
        return jsonify({"erro": str(error), "sucesso": False}), 404


def criar_produto():
    try:
        produto_id = ProdutoService(_db_path()).criar(request.get_json(silent=True))
        return jsonify({
            "dados": {"id": produto_id},
            "sucesso": True,
            "mensagem": "Produto criado",
        }), 201
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def atualizar_produto(produto_id):
    try:
        ProdutoService(_db_path()).atualizar(produto_id, request.get_json(silent=True))
        return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200
    except NotFoundError as error:
        return jsonify({"erro": str(error)}), 404
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def deletar_produto(produto_id):
    try:
        ProdutoService(_db_path()).deletar(produto_id)
        return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200
    except NotFoundError as error:
        return jsonify({"erro": str(error)}), 404


def buscar_produtos():
    try:
        produtos = ProdutoService(_db_path()).pesquisar(
            request.args.get("q", ""),
            request.args.get("categoria"),
            request.args.get("preco_min"),
            request.args.get("preco_max"),
        )
        return jsonify({
            "dados": [produto_publico(row) for row in produtos],
            "total": len(produtos),
            "sucesso": True,
        }), 200
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def listar_usuarios():
    usuarios = UsuarioService(_db_path()).listar()
    return jsonify({"dados": [usuario_publico(row) for row in usuarios], "sucesso": True}), 200


def buscar_usuario(usuario_id):
    try:
        usuario = UsuarioService(_db_path()).buscar(usuario_id)
        return jsonify({"dados": usuario_publico(usuario), "sucesso": True}), 200
    except NotFoundError as error:
        return jsonify({"erro": str(error)}), 404


def criar_usuario():
    try:
        usuario_id = UsuarioService(_db_path()).criar(request.get_json(silent=True))
        return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def login():
    try:
        usuario = UsuarioService(_db_path()).login(request.get_json(silent=True))
        if usuario:
            return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK"}), 200
        return jsonify({"erro": "Email e senha inválidos", "sucesso": False}), 401
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def criar_pedido():
    try:
        resultado = PedidoService(_db_path()).criar(request.get_json(silent=True))
        if "erro" in resultado:
            return jsonify({"erro": resultado["erro"], "sucesso": False}), 400
        return jsonify({
            "dados": resultado,
            "sucesso": True,
            "mensagem": "Pedido criado com sucesso",
        }), 201
    except ValidationError as error:
        return jsonify({"erro": str(error), "sucesso": False}), 400


def listar_pedidos_usuario(usuario_id):
    pedidos = PedidoService(_db_path()).listar_usuario(usuario_id)
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def listar_todos_pedidos():
    pedidos = PedidoService(_db_path()).listar_todos()
    return jsonify({"dados": pedidos, "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    try:
        novo_status = PedidoService(_db_path()).atualizar_status(
            pedido_id, request.get_json(silent=True)
        )
        return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
    except ValidationError as error:
        return jsonify({"erro": str(error)}), 400


def relatorio_vendas():
    relatorio = PedidoService(_db_path()).relatorio()
    return jsonify({"dados": relatorio, "sucesso": True}), 200


def health_check():
    try:
        db = get_db(_db_path())
        cursor = db.cursor()
        cursor.execute("SELECT 1")
        produtos = cursor.execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
        usuarios = cursor.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
        pedidos = cursor.execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": {"produtos": produtos, "usuarios": usuarios, "pedidos": pedidos},
            "versao": "1.0.0",
        }), 200
    except Exception:
        return jsonify({"status": "erro"}), 500
