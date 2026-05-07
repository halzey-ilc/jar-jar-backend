from django.db.models import QuerySet

from apps.leads.models import Lead


def lead_vendor_dashboard_list(user) -> QuerySet[Lead]:
    return (
        Lead.objects.filter(
            vendor__owner=user,
        )
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
            "client",
        )
        .order_by("-created_at")
    )


def lead_vendor_dashboard_get(user, lead_id: str) -> Lead:
    return lead_vendor_dashboard_list(user).get(id=lead_id)


def lead_client_list(user) -> QuerySet[Lead]:
    return (
        Lead.objects.filter(
            client=user,
        )
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
            "client",
        )
        .order_by("-created_at")
    )


def lead_admin_list() -> QuerySet[Lead]:
    return (
        Lead.objects.all()
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
            "client",
        )
        .order_by("-created_at")
    )