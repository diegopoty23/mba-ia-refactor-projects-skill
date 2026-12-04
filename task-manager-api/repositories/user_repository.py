from sqlalchemy import select
from sqlalchemy.orm import joinedload
from database import db
from models.user import User


class UserRepository:
    def all(self):
        return db.session.scalars(select(User).options(joinedload(User.tasks))).unique().all()

    def get(self, user_id):
        return db.session.get(User, user_id)

    def find_by_email(self, email):
        return db.session.scalar(select(User).where(User.email == email))

    def add(self, user):
        db.session.add(user)

    def delete(self, user):
        db.session.delete(user)
