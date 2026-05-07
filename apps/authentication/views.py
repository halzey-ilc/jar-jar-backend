from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.authentication.google import GoogleTokenError
from apps.authentication.serializers import (
    AuthResponseSerializer,
    GoogleAuthSerializer,
    PhoneOTPRequestResponseSerializer,
    PhoneOTPRequestSerializer,
    PhoneOTPVerifySerializer,
)


class PhoneOTPRequestAPIView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = PhoneOTPRequestSerializer

    @extend_schema(
        request=PhoneOTPRequestSerializer,
        responses={200: PhoneOTPRequestResponseSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            data = serializer.save()
        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        return Response(data, status=status.HTTP_200_OK)


class PhoneOTPVerifyAPIView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = PhoneOTPVerifySerializer

    @extend_schema(
        request=PhoneOTPVerifySerializer,
        responses={200: AuthResponseSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = serializer.save()
        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        response_serializer = AuthResponseSerializer(result)
        return Response(response_serializer.data, status=status.HTTP_200_OK)


class GoogleAuthAPIView(GenericAPIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    serializer_class = GoogleAuthSerializer

    @extend_schema(
        request=GoogleAuthSerializer,
        responses={200: AuthResponseSerializer},
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = serializer.save()
        except GoogleTokenError as exc:
            raise ValidationError({"id_token": str(exc)})
        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        response_serializer = AuthResponseSerializer(result)
        return Response(response_serializer.data, status=status.HTTP_200_OK)