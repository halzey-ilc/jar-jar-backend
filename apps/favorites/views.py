from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.favorites.selectors import favorite_user_list
from apps.favorites.serializers import FavoriteCreateSerializer, FavoriteSerializer
from apps.favorites.services import add_favorite, remove_favorite


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class FavoriteListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        favorites = favorite_user_list(request.user)
        serializer = FavoriteSerializer(favorites, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = FavoriteCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            favorite = add_favorite(
                user=request.user,
                vendor_id=serializer.validated_data["vendor_id"],
                request=request,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = FavoriteSerializer(favorite)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class FavoriteDeleteAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, *args, **kwargs):
        remove_favorite(
            user=request.user,
            vendor_id=self.kwargs["vendor_id"],
            request=request,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)