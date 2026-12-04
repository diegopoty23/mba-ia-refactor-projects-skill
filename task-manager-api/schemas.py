from datetime import datetime, timezone


def format_datetime(value):
    return str(value) if value else None


def task_schema(task):
    data = {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "user_id": task.user_id,
        "category_id": task.category_id,
        "created_at": format_datetime(task.created_at),
        "updated_at": format_datetime(task.updated_at),
        "due_date": format_datetime(task.due_date),
        "tags": task.tags.split(",") if task.tags else [],
    }
    data["overdue"] = is_overdue(task)
    return data


def task_list_schema(task):
    data = task_schema(task)
    data["user_name"] = task.user.name if task.user else None
    data["category_name"] = task.category.name if task.category else None
    return data


def is_overdue(task):
    if not task.due_date or task.status in ("done", "cancelled"):
        return False
    due = task.due_date
    now = datetime.utcnow()
    if due.tzinfo is not None:
        from datetime import timezone
        now = datetime.now(timezone.utc)
    return due < now


def user_schema(user):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "active": user.active,
        "created_at": format_datetime(user.created_at),
    }


def user_detail_schema(user, tasks=None):
    data = user_schema(user)
    data["tasks"] = [task_schema(task) for task in (tasks or [])]
    return data


def category_schema(category):
    return {
        "id": category.id,
        "name": category.name,
        "description": category.description,
        "color": category.color,
        "created_at": format_datetime(category.created_at),
    }
