from django.db.models import QuerySet

from apps.favorites.models import Favorite


def favorite_user_list(user) -> QuerySet[Favorite]:
    return (
        Favorite.objects.filter(user=user)
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
        )
        .order_by("-created_at")
    )


def favorite_get_by_user_and_vendor(user, vendor_id: str) -> Favorite | None:
    return (
        Favorite.objects.filter(
            user=user,
            vendor_id=vendor_id,
        )
        .select_related("vendor")
        .first()
    )