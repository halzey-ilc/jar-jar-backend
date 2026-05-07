from django.test import TestCase
from rest_framework.test import APIClient


class CommonAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_health_check(self):
        response = self.client.get("/api/v1/health/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ok")
        self.assertEqual(response.data["service"], "jarjar-api")

    def test_ready_check(self):
        response = self.client.get("/api/v1/ready/")

        self.assertIn(response.status_code, [200, 503])
        self.assertIn("database", response.data)
        self.assertIn("redis", response.data)