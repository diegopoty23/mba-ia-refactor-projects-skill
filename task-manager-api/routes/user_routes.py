from flask import Blueprint
from auth import login_required
from controllers.user_controller import UserController

user_bp = Blueprint("users", __name__)
controller = UserController()

@user_bp.route("/users", methods=["GET"])
def get_users():
    return controller.list()

@user_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    return controller.get(user_id)

@user_bp.route("/users", methods=["POST"])
def create_user():
    return controller.create()

@user_bp.route("/users/<int:user_id>", methods=["PUT"])
@login_required
def update_user(user_id, identity):
    return controller.update(user_id, identity)

@user_bp.route("/users/<int:user_id>", methods=["DELETE"])
@login_required
def delete_user(user_id, identity):
    if identity["role"] != "admin" and identity["user_id"] != user_id:
        from flask import jsonify
        return jsonify({"error": "Permissão negada"}), 403
    return controller.delete(user_id, identity)

@user_bp.route("/users/<int:user_id>/tasks", methods=["GET"])
def get_user_tasks(user_id):
    return controller.tasks(user_id)

@user_bp.route("/login", methods=["POST"])
def login():
    return controller.login()
