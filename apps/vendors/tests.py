from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalog.models import Category, City
from apps.users.models import User, UserRole
from apps.vendors.models import Vendor, VendorService, VendorStatus


class VendorAPITests(TestCase):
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
        self.owner = User.objects.create_user(
            phone="+996700100200",
            password="TestPass123!",
            role=UserRole.VENDOR,
            is_phone_verified=True,
            is_active=True,
        )
        self.vendor = Vendor.objects.create(
            owner=self.owner,
            category=self.category,
            city=self.city,
            business_name="Royal Palace Hall",
            slug="royal-palace-hall",
            description="Премиальный банкетный зал.",
            whatsapp_phone="+996700100200",
            price_from=100000,
            status=VendorStatus.ACTIVE,
            is_featured=True,
        )
        VendorService.objects.create(
            vendor=self.vendor,
            title="Аренда зала",
            description="Зал до 250 гостей.",
            price_from=100000,
            price_to=200000,
            is_active=True,
        )

    def test_vendor_list(self):
        response = self.client.get("/api/v1/vendors/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["slug"], "royal-palace-hall")

    def test_vendor_filter_by_city_and_category(self):
        response = self.client.get(
            "/api/v1/vendors/?city=bishkek&category=banquet-halls"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_vendor_detail(self):
        response = self.client.get("/api/v1/vendors/royal-palace-hall/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["slug"], "royal-palace-hall")
        self.assertEqual(len(response.data["services"]), 1)

    def test_blocked_vendor_not_visible(self):
        self.vendor.status = VendorStatus.BLOCKED
        self.vendor.save(update_fields=["status"])

        response = self.client.get("/api/v1/vendors/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)