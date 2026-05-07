from django.db.models import Count, QuerySet

from apps.analytics.models import EventLog
from apps.favorites.models import Favorite
from apps.leads.models import Lead, LeadStatus
from apps.mediafiles.models import MediaFile, MediaFileStatus
from apps.reviews.models import Review, ReviewStatus
from apps.users.models import User, UserRole
from apps.vendors.models import Vendor, VendorStatus


def event_log_admin_list() -> QuerySet[EventLog]:
    return (
        EventLog.objects.all()
        .select_related("actor")
        .order_by("-created_at")
    )


def admin_analytics_summary() -> dict:
    users = User.objects.all()
    vendors = Vendor.objects.all()
    leads = Lead.objects.all()
    reviews = Review.objects.all()
    media_files = MediaFile.objects.all()
    favorites = Favorite.objects.all()

    latest_events = (
        EventLog.objects.select_related("actor")
        .order_by("-created_at")[:20]
    )

    event_type_counts = (
        EventLog.objects.values("event_type")
        .annotate(count=Count("id"))
        .order_by("-count")
    )

    return {
        "users": {
            "total": users.count(),
            "clients": users.filter(role=UserRole.CLIENT).count(),
            "vendors": users.filter(role=UserRole.VENDOR).count(),
            "admins": users.filter(role=UserRole.ADMIN).count(),
            "phone_verified": users.filter(is_phone_verified=True).count(),
            "email_verified": users.filter(is_email_verified=True).count(),
            "active": users.filter(is_active=True).count(),
        },
        "vendors": {
            "total": vendors.count(),
            "draft": vendors.filter(status=VendorStatus.DRAFT).count(),
            "pending_moderation": vendors.filter(status=VendorStatus.PENDING_MODERATION).count(),
            "active": vendors.filter(status=VendorStatus.ACTIVE).count(),
            "rejected": vendors.filter(status=VendorStatus.REJECTED).count(),
            "blocked": vendors.filter(status=VendorStatus.BLOCKED).count(),
            "featured": vendors.filter(is_featured=True).count(),
        },
        "leads": {
            "total": leads.count(),
            "new": leads.filter(status=LeadStatus.NEW).count(),
            "in_progress": leads.filter(status=LeadStatus.IN_PROGRESS).count(),
            "completed": leads.filter(status=LeadStatus.COMPLETED).count(),
            "cancelled": leads.filter(status=LeadStatus.CANCELLED).count(),
            "spam": leads.filter(status=LeadStatus.SPAM).count(),
        },
        "reviews": {
            "total": reviews.count(),
            "pending": reviews.filter(status=ReviewStatus.PENDING).count(),
            "approved": reviews.filter(status=ReviewStatus.APPROVED).count(),
            "rejected": reviews.filter(status=ReviewStatus.REJECTED).count(),
            "hidden": reviews.filter(status=ReviewStatus.HIDDEN).count(),
        },
        "media": {
            "total": media_files.count(),
            "pending": media_files.filter(status=MediaFileStatus.PENDING).count(),
            "approved": media_files.filter(status=MediaFileStatus.APPROVED).count(),
            "rejected": media_files.filter(status=MediaFileStatus.REJECTED).count(),
            "hidden": media_files.filter(status=MediaFileStatus.HIDDEN).count(),
        },
        "favorites": {
            "total": favorites.count(),
        },
        "events": {
            "total": EventLog.objects.count(),
            "by_type": list(event_type_counts),
            "latest": latest_events,
        },
    }