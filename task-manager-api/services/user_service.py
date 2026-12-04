import re
from database import db
from models.user import User
from repositories.user_repository import UserRepository
from repositories.task_repository import TaskRepository
from services.task_service import ValidationError, NotFoundError

VALID_ROLES = {"user", "admin", "manager"}
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$")


class UserService:
    def __init__(self):
        self.users = UserRepository()
        self.tasks = TaskRepository()

    def list_users(self):
        return self.users.all()

    def get_user(self, user_id):
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado", 404)
        return user

    def create_user(self, data):
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        name = str(data.get("name", "")).strip()
        email = str(data.get("email", "")).strip()
        password = data.get("password")
        if not name:
            raise ValidationError("Nome é obrigatório")
        if not email:
            raise ValidationError("Email é obrigatório")
        if not password:
            raise ValidationError("Senha é obrigatória")
        if not EMAIL_PATTERN.match(email):
            raise ValidationError("Email inválido")
        if len(str(password)) < 4:
            raise ValidationError("Senha deve ter no mínimo 4 caracteres")
        if self.users.find_by_email(email):
            raise ValidationError("Email já cadastrado", 409)

        role = data.get("role", "user")
        if role not in VALID_ROLES:
            raise ValidationError("Role inválido")
        user = User(name=name, email=email, role=role)
        user.set_password(str(password))
        self.users.add(user)
        db.session.commit()
        return user

    def update_user(self, user_id, data, identity):
        user = self.get_user(user_id)
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        if identity["role"] not in ("admin",) and identity["user_id"] != user_id:
            raise ValidationError("Permissão negada", 403)
        if "name" in data:
            user.name = data["name"]
        if "email" in data:
            email = str(data["email"])
            if not EMAIL_PATTERN.match(email):
                raise ValidationError("Email inválido")
            existing = self.users.find_by_email(email)
            if existing and existing.id != user_id:
                raise ValidationError("Email já cadastrado", 409)
            user.email = email
        if "password" in data:
            if len(str(data["password"])) < 4:
                raise ValidationError("Senha muito curta")
            user.set_password(str(data["password"]))
        if "role" in data:
            if identity["role"] != "admin":
                raise ValidationError("Permissão negada", 403)
            if data["role"] not in VALID_ROLES:
                raise ValidationError("Role inválido")
            user.role = data["role"]
        if "active" in data:
            if identity["role"] != "admin":
                raise ValidationError("Permissão negada", 403)
            user.active = bool(data["active"])
        db.session.commit()
        return user

    def delete_user(self, user_id):
        user = self.get_user(user_id)
        for task in self.tasks.find_by_user(user_id):
            db.session.delete(task)
        self.users.delete(user)
        db.session.commit()

    def tasks_by_user(self, user_id):
        self.get_user(user_id)
        return self.tasks.find_by_user(user_id)

    def login(self, data):
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        email = data.get("email")
        password = data.get("password")
        if not email or not password:
            raise ValidationError("Email e senha são obrigatórios")
        user = self.users.find_by_email(email)
        if not user or not user.check_password(password):
            raise ValidationError("Credenciais inválidas", 401)
        if not user.active:
            raise ValidationError("Usuário inativo", 403)
        return user
