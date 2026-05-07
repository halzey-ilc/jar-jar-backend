from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalog.models import Category, City
from apps.leads.models import Lead
from apps.users.models import User, UserRole
from apps.vendors.models import Vendor, VendorStatus


class LeadAPITests(TestCase):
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
            is_active=True,
            ordering=1,
        )
        self.owner = User.objects.create_user(
            phone="+996700111222",
            role=UserRole.VENDOR,
            is_phone_verified=True,
        )
        self.vendor = Vendor.objects.create(
            owner=self.owner,
            category=self.category,
            city=self.city,
            business_name="Royal Palace Hall",
            slug="royal-palace-hall",
            whatsapp_phone="+996700111222",
            status=VendorStatus.ACTIVE,
        )

    def test_create_whatsapp_lead(self):
        response = self.client.post(
            "/api/v1/leads/whatsapp/",
            {
                "vendor_id": str(self.vendor.id),
                "client_name": "Нурмухаммед",
                "client_phone": "+996700123456",
                "event_date": "2026-08-20",
                "guests_count": 150,
                "message": "Здравствуйте, хочу узнать цену.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("whatsapp_redirect_url", response.data)
        self.assertEqual(Lead.objects.count(), 1)

    def test_create_whatsapp_lead_for_blocked_vendor_fails(self):
        self.vendor.status = VendorStatus.BLOCKED
        self.vendor.save(update_fields=["status"])

        response = self.client.post(
            "/api/v1/leads/whatsapp/",
            {
                "vendor_id": str(self.vendor.id),
                "client_name": "Test",
                "client_phone": "+996700123456",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)