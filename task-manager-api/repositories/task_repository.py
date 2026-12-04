from sqlalchemy import select, func, or_
from sqlalchemy.orm import joinedload
from database import db
from models.task import Task


class TaskRepository:
    def all_with_relations(self):
        stmt = select(Task).options(joinedload(Task.user), joinedload(Task.category))
        return db.session.scalars(stmt).unique().all()

    def get(self, task_id):
        return db.session.get(Task, task_id)

    def find_by_user(self, user_id):
        stmt = select(Task).where(Task.user_id == user_id)
        return db.session.scalars(stmt).all()

    def search(self, query="", status="", priority=None, user_id=None):
        stmt = select(Task).options(joinedload(Task.user), joinedload(Task.category))
        if query:
            stmt = stmt.where(or_(Task.title.ilike(f"%{query}%"), Task.description.ilike(f"%{query}%")))
        if status:
            stmt = stmt.where(Task.status == status)
        if priority is not None:
            stmt = stmt.where(Task.priority == priority)
        if user_id is not None:
            stmt = stmt.where(Task.user_id == user_id)
        return db.session.scalars(stmt).unique().all()

    def add(self, task):
        db.session.add(task)

    def delete(self, task):
        db.session.delete(task)

    def count(self):
        return db.session.scalar(select(func.count()).select_from(Task))

    def count_by_status(self, status):
        stmt = select(func.count()).select_from(Task).where(Task.status == status)
        return db.session.scalar(stmt)
