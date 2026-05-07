from django.db.models import QuerySet

from apps.users.models import User


def user_list() -> QuerySet[User]:
    return User.objects.all()


def user_get_by_id(user_id: str) -> User:
    return User.objects.get(id=user_id)


def user_get_by_phone(phone: str) -> User:
    return User.objects.get(phone=phone)


def user_get_by_email(email: str) -> User:
    return User.objects.get(email__iexact=email)