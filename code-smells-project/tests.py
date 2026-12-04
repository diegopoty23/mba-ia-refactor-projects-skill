import os
import sqlite3
import tempfile
import unittest

from app import create_app


class AppTestCase(unittest.TestCase):
    def setUp(self):
        fd, self.db_path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        os.unlink(self.db_path)
        self.app = create_app({
            "TESTING": True,
            "DATABASE": self.db_path,
            "ADMIN_TOKEN": "test-admin-token",
            "DEBUG": False,
        })
        self.client = self.app.test_client()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.unlink(self.db_path)

    def test_health_and_index(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertNotIn("secret_key", payload)
        self.assertEqual(payload["counts"]["produtos"], 10)

        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["mensagem"], "Bem-vindo à API da Loja")

    def test_list_and_search_products(self):
        response = self.client.get("/produtos")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["dados"]), 10)

        response = self.client.get("/produtos/busca?q=mouse")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["dados"][0]["nome"], "Mouse Wireless")

    def test_sql_injection_is_parameterized_for_search(self):
        payload = "' OR 1=1 --"
        response = self.client.get("/produtos/busca?q=" + payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["total"], 0)

    def test_login_hash_and_user_serialization(self):
        response = self.client.post("/login", json={
            "email": "admin@loja.com",
            "senha": "admin123",
        })
        self.assertEqual(response.status_code, 200)

        response = self.client.get("/usuarios")
        payload = response.get_json()
        self.assertEqual(payload["dados"][0]["email"], "admin@loja.com")
        self.assertNotIn("senha", payload["dados"][0])

    def test_create_order_and_stock(self):
        response = self.client.post("/pedidos", json={
            "usuario_id": 1,
            "itens": [{"produto_id": 2, "quantidade": 2}],
        })
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()["dados"]["total"], 179.8)

        response = self.client.get("/produtos/2")
        self.assertEqual(response.get_json()["dados"]["estoque"], 48)

    def test_invalid_order_does_not_change_stock(self):
        response = self.client.post("/pedidos", json={
            "usuario_id": 1,
            "itens": [{"produto_id": 2, "quantidade": 999}],
        })
        self.assertEqual(response.status_code, 400)
        response = self.client.get("/produtos/2")
        self.assertEqual(response.get_json()["dados"]["estoque"], 50)

    def test_admin_requires_token_and_query_is_read_only(self):
        response = self.client.post("/admin/reset-db")
        self.assertEqual(response.status_code, 401)

        response = self.client.post(
            "/admin/query",
            headers={"X-Admin-Token": "test-admin-token"},
            json={"sql": "DELETE FROM produtos"},
        )
        self.assertEqual(response.status_code, 400)

        response = self.client.post(
            "/admin/query",
            headers={"X-Admin-Token": "test-admin-token"},
            json={"sql": "SELECT id, nome FROM produtos"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["dados"]), 10)

    def test_admin_reset_db_with_valid_token(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["counts"]["produtos"], 10)
        self.assertEqual(response.get_json()["counts"]["usuarios"], 3)

        response = self.client.post(
            "/admin/reset-db",
            headers={"X-Admin-Token": "test-admin-token"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["mensagem"], "Banco de dados resetado")
        self.assertTrue(response.get_json()["sucesso"])

        with sqlite3.connect(self.db_path) as db:
            for table in ("itens_pedido", "pedidos", "produtos", "usuarios"):
                count = db.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
                self.assertEqual(count, 0, "{} deve estar vazio".format(table))


if __name__ == "__main__":
    unittest.main()
