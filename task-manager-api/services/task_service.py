from datetime import datetime
from database import db
from models.task import Task
from repositories.task_repository import TaskRepository
from repositories.user_repository import UserRepository
from repositories.category_repository import CategoryRepository

VALID_STATUSES = {"pending", "in_progress", "done", "cancelled"}


class ValidationError(Exception):
    def __init__(self, message, status_code=400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(ValidationError):
    pass


class TaskService:
    def __init__(self):
        self.tasks = TaskRepository()
        self.users = UserRepository()
        self.categories = CategoryRepository()

    def list_tasks(self):
        return self.tasks.all_with_relations()

    def get_task(self, task_id):
        task = self.tasks.get(task_id)
        if not task:
            raise NotFoundError("Task não encontrada", 404)
        return task

    def create_task(self, data):
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        title = str(data.get("title", "")).strip()
        if not title:
            raise ValidationError("Título é obrigatório")
        if len(title) < 3:
            raise ValidationError("Título muito curto")
        if len(title) > 200:
            raise ValidationError("Título muito longo")

        status = data.get("status", "pending")
        if status not in VALID_STATUSES:
            raise ValidationError("Status inválido")
        try:
            priority = int(data.get("priority", 3))
        except (TypeError, ValueError):
            raise ValidationError("Prioridade deve ser entre 1 e 5")
        if isinstance(data.get("priority", 3), bool) or priority < 1 or priority > 5:
            raise ValidationError("Prioridade deve ser entre 1 e 5")

        user_id = data.get("user_id")
        category_id = data.get("category_id")
        if user_id and not self.users.get(user_id):
            raise NotFoundError("Usuário não encontrado", 404)
        if category_id and not self.categories.get(category_id):
            raise NotFoundError("Categoria não encontrada", 404)

        task = Task(
            title=title,
            description=data.get("description", ""),
            status=status,
            priority=priority,
            user_id=user_id,
            category_id=category_id,
        )
        if data.get("due_date"):
            try:
                task.due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")
            except (TypeError, ValueError):
                raise ValidationError("Formato de data inválido. Use YYYY-MM-DD")
        tags = data.get("tags")
        task.tags = ",".join(str(tag) for tag in tags) if isinstance(tags, list) else (str(tags) if tags else None)

        self.tasks.add(task)
        db.session.commit()
        return task

    def update_task(self, task_id, data):
        task = self.get_task(task_id)
        if not isinstance(data, dict):
            raise ValidationError("Dados inválidos")
        if "title" in data:
            title = str(data["title"]).strip()
            if len(title) < 3:
                raise ValidationError("Título muito curto")
            if len(title) > 200:
                raise ValidationError("Título muito longo")
            task.title = title
        if "description" in data:
            task.description = data["description"]
        if "status" in data:
            if data["status"] not in VALID_STATUSES:
                raise ValidationError("Status inválido")
            task.status = data["status"]
        if "priority" in data:
            try:
                priority = int(data["priority"])
            except (TypeError, ValueError):
                raise ValidationError("Prioridade deve ser entre 1 e 5")
            if priority < 1 or priority > 5:
                raise ValidationError("Prioridade deve ser entre 1 e 5")
            task.priority = priority
        if "user_id" in data:
            user_id = data["user_id"]
            if user_id and not self.users.get(user_id):
                raise NotFoundError("Usuário não encontrado", 404)
            task.user_id = user_id
        if "category_id" in data:
            category_id = data["category_id"]
            if category_id and not self.categories.get(category_id):
                raise NotFoundError("Categoria não encontrada", 404)
            task.category_id = category_id
        if "due_date" in data:
            if data["due_date"]:
                try:
                    task.due_date = datetime.strptime(data["due_date"], "%Y-%m-%d")
                except (TypeError, ValueError):
                    raise ValidationError("Formato de data inválido")
            else:
                task.due_date = None
        if "tags" in data:
            tags = data["tags"]
            task.tags = ",".join(str(tag) for tag in tags) if isinstance(tags, list) else (str(tags) if tags else None)
        task.updated_at = datetime.utcnow()
        db.session.commit()
        return task

    def delete_task(self, task_id):
        task = self.get_task(task_id)
        self.tasks.delete(task)
        db.session.commit()

    def search(self, args):
        def optional_int(name):
            value = args.get(name, "")
            if not value:
                return None
            try:
                return int(value)
            except (TypeError, ValueError):
                raise ValidationError(f"{name} inválido")

        priority = optional_int("priority")
        user_id = optional_int("user_id")
        if priority is not None and priority not in range(1, 6):
            raise ValidationError("Prioridade deve ser entre 1 e 5")
        return self.tasks.search(args.get("q", ""), args.get("status", ""), priority, user_id)

    def stats(self):
        total = self.tasks.count()
        done = self.tasks.count_by_status("done")
        return {
            "total": total,
            "pending": self.tasks.count_by_status("pending"),
            "in_progress": self.tasks.count_by_status("in_progress"),
            "done": done,
            "cancelled": self.tasks.count_by_status("cancelled"),
            "overdue": sum(1 for task in self.tasks.all_with_relations() if task.due_date and task.status not in ("done", "cancelled") and task.due_date < datetime.utcnow()),
            "completion_rate": round((done / total) * 100, 2) if total else 0,
        }
