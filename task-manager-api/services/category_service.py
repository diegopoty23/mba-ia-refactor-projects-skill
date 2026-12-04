from database import db
from models.category import Category
from repositories.category_repository import CategoryRepository
from services.task_service import ValidationError, NotFoundError


class CategoryService:
    def __init__(self):
        self.categories = CategoryRepository()

    def list_categories(self):
        return self.categories.all_with_counts()

    def get_category(self, category_id):
        category = self.categories.get(category_id)
        if not category:
            raise NotFoundError("Categoria não encontrada", 404)
        return category

    def create_category(self, data):
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        name = str(data.get("name", "")).strip()
        if not name:
            raise ValidationError("Nome é obrigatório")
        category = Category(name=name, description=data.get("description", ""), color=data.get("color", "#000000"))
        self.categories.add(category)
        db.session.commit()
        return category

    def update_category(self, category_id, data):
        category = self.get_category(category_id)
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        if "name" in data:
            category.name = data["name"]
        if "description" in data:
            category.description = data["description"]
        if "color" in data:
            category.color = data["color"]
        db.session.commit()
        return category

    def delete_category(self, category_id):
        category = self.get_category(category_id)
        self.categories.delete(category)
        db.session.commit()
