from django.urls import path

from apps.mediafiles.views import (
    AdminMediaFileListAPIView,
    AdminMediaFileModerationAPIView,
    MediaFileDetailAPIView,
    MediaFileListUploadAPIView,
    VendorPublicMediaFileListAPIView,
)


urlpatterns = [
    path("", MediaFileListUploadAPIView.as_view(), name="media-file-list-upload"),
    path("<uuid:media_id>/", MediaFileDetailAPIView.as_view(), name="media-file-detail"),

    path("admin/", AdminMediaFileListAPIView.as_view(), name="admin-media-file-list"),
    path("admin/<uuid:media_id>/moderate/", AdminMediaFileModerationAPIView.as_view(), name="admin-media-file-moderate"),

    path("vendors/<slug:vendor_slug>/", VendorPublicMediaFileListAPIView.as_view(), name="vendor-public-media-list"),
]