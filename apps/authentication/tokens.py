from rest_framework_simplejwt.tokens import RefreshToken

from apps.users.models import User


def create_jwt_pair_for_user(user: User) -> dict[str, str]:
    refresh = RefreshToken.for_user(user)

    refresh["role"] = user.role
    refresh["phone"] = user.phone
    refresh["email"] = user.email
    refresh["is_phone_verified"] = user.is_phone_verified

    access = refresh.access_token
    access["role"] = user.role
    access["phone"] = user.phone
    access["email"] = user.email
    access["is_phone_verified"] = user.is_phone_verified

    return {
        "refresh": str(refresh),
        "access": str(access),
    }