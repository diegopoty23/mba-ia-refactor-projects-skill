import unittest

from app import create_app
from config import TestConfig
from database import db
from models.category import Category
from models.task import Task
from models.user import User


class TaskManagerApiTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        with self.app.app_context():
            db.drop_all()
            db.create_all()
            admin = User(name="Admin", email="admin@test.com", role="admin", active=True)
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()
            self.admin_id = admin.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def login(self, email="admin@test.com", password="admin123"):
        response = self.client.post("/login", json={"email": email, "password": password})
        self.assertEqual(response.status_code, 200)
        return response.get_json()["token"]

    def auth(self, token):
        return {"Authorization": f"Bearer {token}"}

    def test_health_and_index(self):
        self.assertEqual(self.client.get("/health").status_code, 200)
        self.assertEqual(self.client.get("/").get_json()["message"], "Task Manager API")

    def test_create_user_hashes_password_and_does_not_expose_it(self):
        response = self.client.post("/users", json={
            "name": "Novo",
            "email": "novo@test.com",
            "password": "senha123",
            "role": "admin",
        })
        self.assertEqual(response.status_code, 201)
        data = response.get_json()
        self.assertNotIn("password", data)
        with self.app.app_context():
            user = db.session.get(User, data["id"])
            self.assertEqual(user.role, "user")
            self.assertNotEqual(user.password, "senha123")
            self.assertNotEqual(len(user.password), 32)

    def test_login_returns_signed_token_instead_of_fake_jwt(self):
        token = self.login()
        self.assertNotIn("fake-jwt-token", token)
        self.assertGreater(len(token), 20)

    def test_login_rejects_invalid_credentials(self):
        response = self.client.post("/login", json={"email": "admin@test.com", "password": "errada"})
        self.assertEqual(response.status_code, 401)

    def test_mutation_requires_authentication(self):
        response = self.client.post("/tasks", json={"title": "Tarefa"})
        self.assertEqual(response.status_code, 401)

    def test_task_crud_with_authentication(self):
        token = self.login()
        created = self.client.post("/tasks", json={
            "title": "Tarefa teste",
            "description": "Descrição",
            "status": "pending",
            "priority": 2,
            "tags": ["api", "test"],
        }, headers=self.auth(token))
        self.assertEqual(created.status_code, 201)
        task_id = created.get_json()["id"]
        self.assertEqual(self.client.get(f"/tasks/{task_id}").status_code, 200)
        updated = self.client.put(f"/tasks/{task_id}", json={"status": "done"}, headers=self.auth(token))
        self.assertEqual(updated.status_code, 200)
        deleted = self.client.delete(f"/tasks/{task_id}", headers=self.auth(token))
        self.assertEqual(deleted.status_code, 200)

    def test_invalid_search_parameters_return_400(self):
        response = self.client.get("/tasks/search?priority=abc")
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_category_mutation_requires_admin(self):
        regular = User(name="User", email="user@test.com", role="user", active=True)
        regular.set_password("senha123")
        with self.app.app_context():
            db.session.add(regular)
            db.session.commit()
            regular_id = regular.id
        login = self.client.post("/login", json={"email": "user@test.com", "password": "senha123"})
        token = login.get_json()["token"]
        response = self.client.post("/categories", json={"name": "Backend"}, headers=self.auth(token))
        self.assertEqual(response.status_code, 403)

    def test_admin_can_create_category(self):
        token = self.login()
        response = self.client.post("/categories", json={"name": "Backend"}, headers=self.auth(token))
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["name"], "Backend")

    def test_legacy_md5_password_is_migrated_on_successful_login(self):
        with self.app.app_context():
            import hashlib
            legacy = User(name="Legacy", email="legacy@test.com", role="user", active=True)
            legacy.password = hashlib.md5(b"legacy123").hexdigest()
            db.session.add(legacy)
            db.session.commit()
        response = self.client.post("/login", json={"email": "legacy@test.com", "password": "legacy123"})
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            legacy = db.session.execute(db.select(User).where(User.email == "legacy@test.com")).scalar_one()
            self.assertNotEqual(len(legacy.password), 32)

    def test_report_and_user_task_contracts(self):
        token = self.login()
        self.assertEqual(self.client.get("/reports/summary", headers=self.auth(token)).status_code, 200)
        response = self.client.get(f"/reports/user/{self.admin_id}", headers=self.auth(token))
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
