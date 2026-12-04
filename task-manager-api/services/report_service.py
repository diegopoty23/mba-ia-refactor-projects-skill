from datetime import datetime, timedelta
from sqlalchemy import select, func
from database import db
from models.task import Task
from models.user import User
from models.category import Category
from repositories.category_repository import CategoryRepository
from repositories.user_repository import UserRepository
from repositories.task_repository import TaskRepository
from services.task_service import NotFoundError


class ReportService:
    def __init__(self):
        self.tasks = TaskRepository()
        self.users = UserRepository()
        self.categories = CategoryRepository()

    def summary(self):
        now = datetime.utcnow()
        recent = now - timedelta(days=7)
        total_tasks = self.tasks.count()
        all_tasks = self.tasks.all_with_relations()
        overdue = [task for task in all_tasks if task.due_date and task.due_date < now and task.status not in ("done", "cancelled")]
        status_counts = {status: self.tasks.count_by_status(status) for status in ("pending", "in_progress", "done", "cancelled")}
        priority_keys = ((1, "critical"), (2, "high"), (3, "medium"), (4, "low"), (5, "minimal"))
        priority_counts = {}
        for priority, key in priority_keys:
            priority_counts[key] = db.session.scalar(select(func.count()).select_from(Task).where(Task.priority == priority))

        users = self.users.all()
        user_stats = []
        for user in users:
            user_tasks = [task for task in all_tasks if task.user_id == user.id]
            completed = sum(task.status == "done" for task in user_tasks)
            total = len(user_tasks)
            user_stats.append({
                "user_id": user.id,
                "user_name": user.name,
                "total_tasks": total,
                "completed_tasks": completed,
                "completion_rate": round((completed / total) * 100, 2) if total else 0,
            })

        recent_created = db.session.scalar(select(func.count()).select_from(Task).where(Task.created_at >= recent))
        recent_done = db.session.scalar(select(func.count()).select_from(Task).where(Task.status == "done", Task.updated_at >= recent))

        return {
            "generated_at": str(now),
            "overview": {
                "total_tasks": total_tasks,
                "total_users": db.session.scalar(select(func.count()).select_from(User)),
                "total_categories": db.session.scalar(select(func.count()).select_from(Category)),
            },
            "tasks_by_status": status_counts,
            "tasks_by_priority": priority_counts,
            "overdue": {
                "count": len(overdue),
                "tasks": [{
                    "id": task.id,
                    "title": task.title,
                    "due_date": str(task.due_date),
                    "days_overdue": (now - task.due_date).days,
                } for task in overdue],
            },
            "recent_activity": {
                "tasks_created_last_7_days": recent_created,
                "tasks_completed_last_7_days": recent_done,
            },
            "user_productivity": user_stats,
        }

    def user_report(self, user_id):
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("Usuário não encontrado", 404)
        tasks = self.tasks.find_by_user(user_id)
        done = sum(task.status == "done" for task in tasks)
        pending = sum(task.status == "pending" for task in tasks)
        in_progress = sum(task.status == "in_progress" for task in tasks)
        cancelled = sum(task.status == "cancelled" for task in tasks)
        now = datetime.utcnow()
        overdue = sum(task.due_date is not None and task.due_date < now and task.status not in ("done", "cancelled") for task in tasks)
        high_priority = sum(task.priority <= 2 for task in tasks)
        total = len(tasks)
        return {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "statistics": {
                "total_tasks": total,
                "done": done,
                "pending": pending,
                "in_progress": in_progress,
                "cancelled": cancelled,
                "overdue": overdue,
                "high_priority": high_priority,
                "completion_rate": round((done / total) * 100, 2) if total else 0,
            },
        }
