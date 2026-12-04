from flask import Blueprint
from auth import login_required
from controllers.task_controller import TaskController

task_bp = Blueprint("tasks", __name__)
controller = TaskController()

@task_bp.route("/tasks", methods=["GET"])
def get_tasks():
    return controller.list()

@task_bp.route("/tasks/search", methods=["GET"])
def search_tasks():
    return controller.search()

@task_bp.route("/tasks/stats", methods=["GET"])
def task_stats():
    return controller.stats()

@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    return controller.get(task_id)

@task_bp.route("/tasks", methods=["POST"])
@login_required
def create_task(identity):
    return controller.create(identity)

@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@login_required
def update_task(task_id, identity):
    return controller.update(task_id, identity)

@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@login_required
def delete_task(task_id, identity):
    return controller.delete(task_id, identity)
