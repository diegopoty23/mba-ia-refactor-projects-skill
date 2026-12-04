from sqlalchemy import select, func
from database import db
from models.category import Category
from models.task import Task


class CategoryRepository:
    def all_with_counts(self):
        stmt = (
            select(Category, func.count(Task.id))
            .outerjoin(Task, Task.category_id == Category.id)
            .group_by(Category.id)
        )
        return db.session.execute(stmt).all()

    def all(self):
        return db.session.scalars(select(Category)).all()

    def get(self, category_id):
        return db.session.get(Category, category_id)

    def add(self, category):
        db.session.add(category)

    def delete(self, category):
        db.session.delete(category)
