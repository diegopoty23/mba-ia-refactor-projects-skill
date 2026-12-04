from flask import Blueprint
from auth import login_required, roles_required
from controllers.report_controller import ReportController

report_bp = Blueprint("reports", __name__)
controller = ReportController()

@report_bp.route("/reports/summary", methods=["GET"])
@login_required
def summary_report(identity):
    return controller.summary()

@report_bp.route("/reports/user/<int:user_id>", methods=["GET"])
@login_required
def user_report(user_id, identity):
    if identity["role"] != "admin" and identity["user_id"] != user_id:
        from flask import jsonify
        return jsonify({"error": "Permissão negada"}), 403
    return controller.user(user_id)

@report_bp.route("/categories", methods=["GET"])
def get_categories():
    return controller.list_categories()

@report_bp.route("/categories", methods=["POST"])
@roles_required("admin")
def create_category(identity):
    return controller.create_category()

@report_bp.route("/categories/<int:cat_id>", methods=["PUT"])
@roles_required("admin")
def update_category(cat_id, identity):
    return controller.update_category(cat_id)

@report_bp.route("/categories/<int:cat_id>", methods=["DELETE"])
@roles_required("admin")
def delete_category(cat_id, identity):
    return controller.delete_category(cat_id)
