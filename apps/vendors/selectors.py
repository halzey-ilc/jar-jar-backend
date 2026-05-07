from decimal import Decimal

from django.db.models import Avg, Exists, OuterRef, QuerySet

from apps.favorites.models import Favorite
from apps.leads.models import Lead, LeadStatus
from apps.mediafiles.models import MediaFile, MediaFileStatus
from apps.reviews.models import Review, ReviewStatus
from apps.vendors.models import Vendor, VendorService, VendorStatus


def with_favorite_status(queryset: QuerySet[Vendor], user=None) -> QuerySet[Vendor]:
    if not user or not user.is_authenticated:
        return queryset

    return queryset.annotate(
        is_favorited=Exists(
            Favorite.objects.filter(
                user=user,
                vendor_id=OuterRef("id"),
            )
        )
    )


def vendor_public_list(user=None) -> QuerySet[Vendor]:
    queryset = (
        Vendor.objects.filter(
            status=VendorStatus.ACTIVE,
            city__is_active=True,
            category__is_active=True,
        )
        .select_related(
            "owner",
            "city",
            "category",
        )
        .prefetch_related(
            "services",
        )
    )

    return with_favorite_status(queryset, user=user)


def vendor_public_get_by_slug(slug: str, user=None) -> Vendor:
    return vendor_public_list(user=user).get(slug=slug)


def vendor_owner_list(user) -> QuerySet[Vendor]:
    return (
        Vendor.objects.filter(owner=user)
        .select_related(
            "city",
            "category",
        )
        .prefetch_related(
            "services",
        )
        .order_by("-created_at")
    )


def vendor_owner_get(user, vendor_id: str) -> Vendor:
    return vendor_owner_list(user).get(id=vendor_id)


def vendor_admin_list() -> QuerySet[Vendor]:
    return (
        Vendor.objects.all()
        .select_related(
            "owner",
            "city",
            "category",
        )
        .prefetch_related(
            "services",
        )
        .order_by("-created_at")
    )


def vendor_admin_get(vendor_id: str) -> Vendor:
    return vendor_admin_list().get(id=vendor_id)


def vendor_service_list(vendor: Vendor) -> QuerySet[VendorService]:
    return vendor.services.filter(is_active=True).order_by("created_at")


def vendor_owner_service_list(user, vendor_id: str) -> QuerySet[VendorService]:
    return (
        VendorService.objects.filter(
            vendor_id=vendor_id,
            vendor__owner=user,
        )
        .select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
        )
        .order_by("created_at")
    )


def vendor_owner_service_get(user, service_id: str) -> VendorService:
    return (
        VendorService.objects.select_related(
            "vendor",
            "vendor__city",
            "vendor__category",
        )
        .get(
            id=service_id,
            vendor__owner=user,
        )
    )


def vendor_dashboard_summary(user) -> dict:
    vendors = Vendor.objects.filter(owner=user)
    leads = Lead.objects.filter(vendor__owner=user)
    reviews = Review.objects.filter(vendor__owner=user)
    media_files = MediaFile.objects.filter(vendor__owner=user)

    vendor_rating = vendors.aggregate(value=Avg("rating_avg"))["value"] or Decimal("0.00")

    return {
        "vendors_total": vendors.count(),
        "vendors_draft": vendors.filter(status=VendorStatus.DRAFT).count(),
        "vendors_pending_moderation": vendors.filter(status=VendorStatus.PENDING_MODERATION).count(),
        "vendors_active": vendors.filter(status=VendorStatus.ACTIVE).count(),
        "vendors_rejected": vendors.filter(status=VendorStatus.REJECTED).count(),
        "vendors_blocked": vendors.filter(status=VendorStatus.BLOCKED).count(),

        "leads_total": leads.count(),
        "leads_new": leads.filter(status=LeadStatus.NEW).count(),
        "leads_in_progress": leads.filter(status=LeadStatus.IN_PROGRESS).count(),
        "leads_completed": leads.filter(status=LeadStatus.COMPLETED).count(),
        "leads_cancelled": leads.filter(status=LeadStatus.CANCELLED).count(),
        "leads_spam": leads.filter(status=LeadStatus.SPAM).count(),

        "reviews_total": reviews.count(),
        "reviews_pending": reviews.filter(status=ReviewStatus.PENDING).count(),
        "reviews_approved": reviews.filter(status=ReviewStatus.APPROVED).count(),
        "reviews_rejected": reviews.filter(status=ReviewStatus.REJECTED).count(),
        "reviews_hidden": reviews.filter(status=ReviewStatus.HIDDEN).count(),

        "media_total": media_files.count(),
        "media_pending": media_files.filter(status=MediaFileStatus.PENDING).count(),
        "media_approved": media_files.filter(status=MediaFileStatus.APPROVED).count(),
        "media_rejected": media_files.filter(status=MediaFileStatus.REJECTED).count(),

        "rating_avg": round(Decimal(str(vendor_rating)), 2),
    }