import os
import unittest
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


@patch.dict(os.environ, {"TFA_MODEL": ""})
class Reports(unittest.TestCase):
    def ask(self, question):
        return client.request("POST", "/api/chat", json={"question": question})

    def test_totals(self):
        d = client.get("/api/dashboard").json()
        self.assertEqual((d["value"], d["low"], d["orders"], d["spend"]),
                         (462050, 3, 5, 280000))

    def test_questions(self):
        for q, expected in [("Kitna stock kam hai?", "Cotton yarn +18"),
                            ("vendor spend", "118,000"), ("stock value", "462,050"),
                            ("overview", "5 purchase orders"), ("weather", "Try")]:
            self.assertIn(expected, self.ask(q).json()["answer"])

    def test_blank(self):
        self.assertEqual(self.ask("  ").status_code, 422)

    def test_frontend(self):
        for path in ["/", "/style.css", "/script.js"]:
            self.assertEqual(client.get(path).status_code, 200)

    def test_offline(self):
        os.environ["TFA_MODEL"] = "demo"
        with patch("httpx.Client.post", side_effect=httpx.ConnectError("offline")):
            result = self.ask("low stock").json()
            self.assertIn("unavailable", result["mode"])
            self.assertIn("Cotton yarn", result["answer"])
