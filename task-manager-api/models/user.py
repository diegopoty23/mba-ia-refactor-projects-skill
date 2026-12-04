from database import db
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
import hashlib
import hmac

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='user')
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at)
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        if len(self.password) == 32:
            legacy = hashlib.md5(pwd.encode()).hexdigest()
            if hmac.compare_digest(self.password, legacy):
                self.set_password(pwd)
                db.session.commit()
                return True
            return False
        return check_password_hash(self.password, pwd)

    def is_admin(self):
        if self.role == 'admin':
            return True
        else:
            return False
