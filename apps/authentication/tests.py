from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.authentication.models import PhoneOTP
from apps.users.models import User


@override_settings(
    OTP_DEBUG_RETURN_CODE=True,
    CELERY_TASK_ALWAYS_EAGER=True,
    CELERY_TASK_EAGER_PROPAGATES=True,
)
class AuthenticationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.phone = "+996700123456"

    def test_otp_request(self):
        response = self.client.post(
            "/api/v1/auth/otp/request/",
            {
                "phone": self.phone,
                "purpose": "login",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["phone"], self.phone)
        self.assertEqual(response.data["purpose"], "login")
        self.assertIn("debug_code", response.data)

        self.assertEqual(PhoneOTP.objects.filter(phone=self.phone).count(), 1)

    def test_otp_verify_creates_user_and_returns_tokens(self):
        request_response = self.client.post(
            "/api/v1/auth/otp/request/",
            {
                "phone": self.phone,
                "purpose": "login",
            },
            format="json",
        )

        code = request_response.data["debug_code"]

        verify_response = self.client.post(
            "/api/v1/auth/otp/verify/",
            {
                "phone": self.phone,
                "code": code,
                "purpose": "login",
            },
            format="json",
        )

        self.assertEqual(verify_response.status_code, 200)
        self.assertIn("tokens", verify_response.data)
        self.assertIn("access", verify_response.data["tokens"])
        self.assertIn("refresh", verify_response.data["tokens"])

        user = User.objects.get(phone=self.phone)

        self.assertTrue(user.is_phone_verified)
        self.assertEqual(verify_response.data["user"]["phone"], self.phone)

    def test_otp_verify_with_wrong_code_fails(self):
        self.client.post(
            "/api/v1/auth/otp/request/",
            {
                "phone": self.phone,
                "purpose": "login",
            },
            format="json",
        )

        response = self.client.post(
            "/api/v1/auth/otp/verify/",
            {
                "phone": self.phone,
                "code": "000000",
                "purpose": "login",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)