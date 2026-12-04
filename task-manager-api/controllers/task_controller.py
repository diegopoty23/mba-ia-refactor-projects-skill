from flask import jsonify, request
from services.task_service import TaskService
from schemas import task_schema, task_list_schema


class TaskController:
    def __init__(self):
        self.service = TaskService()

    def list(self):
        tasks = self.service.list_tasks()
        return jsonify([task_list_schema(task) for task in tasks]), 200

    def get(self, task_id):
        return jsonify(task_schema(self.service.get_task(task_id))), 200

    def create(self, identity):
        task = self.service.create_task(request.get_json(silent=True))
        return jsonify(task_schema(task)), 201

    def update(self, task_id, identity):
        task = self.service.update_task(task_id, request.get_json(silent=True))
        return jsonify(task_schema(task)), 200

    def delete(self, task_id, identity):
        self.service.delete_task(task_id)
        return jsonify({"message": "Task deletada com sucesso"}), 200

    def search(self):
        tasks = self.service.search(request.args)
        return jsonify([task_schema(task) for task in tasks]), 200

    def stats(self):
        return jsonify(self.service.stats()), 200
