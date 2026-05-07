from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalog.models import Category, City


class CatalogAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()

        self.city = City.objects.create(
            name="Бишкек",
            slug="bishkek",
            is_active=True,
            ordering=1,
        )
        self.category = Category.objects.create(
            name="Банкетные залы",
            slug="banquet-halls",
            description="Залы для мероприятий.",
            is_active=True,
            ordering=1,
        )

    def test_city_list(self):
        response = self.client.get("/api/v1/catalog/cities/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "bishkek")

    def test_category_list(self):
        response = self.client.get("/api/v1/catalog/categories/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "banquet-halls")

    def test_inactive_city_not_visible(self):
        City.objects.create(
            name="Hidden city",
            slug="hidden-city",
            is_active=False,
            ordering=2,
        )

        response = self.client.get("/api/v1/catalog/cities/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)