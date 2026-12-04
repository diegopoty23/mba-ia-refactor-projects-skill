from flask import jsonify, request
from auth import create_token
from services.user_service import UserService
from schemas import user_schema, user_detail_schema


class UserController:
    def __init__(self):
        self.service = UserService()

    def list(self):
        users = self.service.list_users()
        result = []
        for user in users:
            data = user_schema(user)
            data["task_count"] = len(user.tasks)
            result.append(data)
        return jsonify(result), 200

    def get(self, user_id):
        user = self.service.get_user(user_id)
        return jsonify(user_detail_schema(user, user.tasks)), 200

    def create(self):
        data = request.get_json(silent=True)
        if isinstance(data, dict):
            data = dict(data)
            data["role"] = "user"
        user = self.service.create_user(data)
        return jsonify(user_schema(user)), 201

    def update(self, user_id, identity):
        user = self.service.update_user(user_id, request.get_json(silent=True), identity)
        return jsonify(user_schema(user)), 200

    def delete(self, user_id, identity):
        self.service.delete_user(user_id)
        return jsonify({"message": "Usuário deletado com sucesso"}), 200

    def tasks(self, user_id):
        user = self.service.get_user(user_id)
        tasks = self.service.tasks_by_user(user_id)
        return jsonify([{
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority,
            "created_at": str(task.created_at),
            "due_date": str(task.due_date) if task.due_date else None,
            "overdue": False,
        } for task in tasks]), 200

    def login(self):
        user = self.service.login(request.get_json(silent=True))
        return jsonify({
            "message": "Login realizado com sucesso",
            "user": user_schema(user),
            "token": create_token(user),
        }), 200
