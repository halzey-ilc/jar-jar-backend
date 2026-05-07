from django.urls import path

from apps.reviews.views import (
    AdminReviewListAPIView,
    AdminReviewModerationAPIView,
    MyReviewDetailAPIView,
    MyReviewListAPIView,
    ReviewCreateAPIView,
    VendorPublicReviewListAPIView,
)


urlpatterns = [
    path("", ReviewCreateAPIView.as_view(), name="review-create"),
    path("me/", MyReviewListAPIView.as_view(), name="my-review-list"),
    path("me/<uuid:review_id>/", MyReviewDetailAPIView.as_view(), name="my-review-detail"),

    path("admin/", AdminReviewListAPIView.as_view(), name="admin-review-list"),
    path("admin/<uuid:review_id>/moderate/", AdminReviewModerationAPIView.as_view(), name="admin-review-moderate"),

    path("vendors/<slug:vendor_slug>/", VendorPublicReviewListAPIView.as_view(), name="vendor-public-review-list"),
]