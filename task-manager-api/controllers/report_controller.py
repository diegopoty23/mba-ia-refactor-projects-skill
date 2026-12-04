from flask import jsonify
from services.report_service import ReportService
from services.category_service import CategoryService
from schemas import category_schema
from flask import request


class ReportController:
    def __init__(self):
        self.reports = ReportService()
        self.categories = CategoryService()

    def summary(self):
        return jsonify(self.reports.summary()), 200

    def user(self, user_id):
        return jsonify(self.reports.user_report(user_id)), 200

    def list_categories(self):
        result = []
        for category, task_count in self.categories.list_categories():
            data = category_schema(category)
            data["task_count"] = task_count
            result.append(data)
        return jsonify(result), 200

    def create_category(self):
        category = self.categories.create_category(request.get_json(silent=True))
        return jsonify(category_schema(category)), 201

    def update_category(self, category_id):
        category = self.categories.update_category(category_id, request.get_json(silent=True))
        return jsonify(category_schema(category)), 200

    def delete_category(self, category_id):
        self.categories.delete_category(category_id)
        return jsonify({"message": "Categoria deletada"}), 200
