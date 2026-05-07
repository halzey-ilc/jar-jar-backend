from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.authentication.views import GoogleAuthAPIView, PhoneOTPRequestAPIView, PhoneOTPVerifyAPIView


urlpatterns = [
    path("otp/request/", PhoneOTPRequestAPIView.as_view(), name="auth-otp-request"),
    path("otp/verify/", PhoneOTPVerifyAPIView.as_view(), name="auth-otp-verify"),
    path("google/", GoogleAuthAPIView.as_view(), name="auth-google"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
]