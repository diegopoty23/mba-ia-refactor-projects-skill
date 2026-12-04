from functools import wraps
from flask import current_app, request, jsonify
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer


def create_token(user):
    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"], salt="task-manager-auth"
    )
    return serializer.dumps({"user_id": user.id, "role": user.role, "active": user.active})


def verify_token(token):
    serializer = URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"], salt="task-manager-auth"
    )
    try:
        data = serializer.loads(token, max_age=24 * 60 * 60)
    except (BadSignature, SignatureExpired):
        return None
    return data


def get_bearer_token():
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header[7:].strip() or None


def current_token_identity():
    token = get_bearer_token()
    return verify_token(token) if token else None


def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        identity = current_token_identity()
        if not identity or not identity.get("active"):
            return jsonify({"error": "Autenticação obrigatória"}), 401
        kwargs["identity"] = identity
        return fn(*args, **kwargs)

    return wrapped


def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            identity = current_token_identity()
            if not identity or not identity.get("active"):
                return jsonify({"error": "Autenticação obrigatória"}), 401
            if identity.get("role") not in roles:
                return jsonify({"error": "Permissão negada"}), 403
            kwargs["identity"] = identity
            return fn(*args, **kwargs)

        return wrapped

    return decorator
