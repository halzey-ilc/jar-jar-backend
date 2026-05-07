from django.urls import path

from apps.vendors.views import (
    AdminVendorListAPIView,
    AdminVendorModerationAPIView,
    MyVendorDashboardSummaryAPIView,
    MyVendorDetailUpdateAPIView,
    MyVendorListCreateAPIView,
    MyVendorServiceDetailAPIView,
    MyVendorServiceListCreateAPIView,
    VendorDetailAPIView,
    VendorListAPIView,
)


urlpatterns = [
    path("", VendorListAPIView.as_view(), name="vendor-list"),

    path("dashboard/summary/", MyVendorDashboardSummaryAPIView.as_view(), name="my-vendor-dashboard-summary"),

    path("me/", MyVendorListCreateAPIView.as_view(), name="my-vendor-list-create"),
    path("me/<uuid:vendor_id>/", MyVendorDetailUpdateAPIView.as_view(), name="my-vendor-detail-update"),
    path("me/<uuid:vendor_id>/services/", MyVendorServiceListCreateAPIView.as_view(), name="my-vendor-service-list-create"),
    path("services/<uuid:service_id>/", MyVendorServiceDetailAPIView.as_view(), name="my-vendor-service-detail"),

    path("admin/", AdminVendorListAPIView.as_view(), name="admin-vendor-list"),
    path("admin/<uuid:vendor_id>/moderate/", AdminVendorModerationAPIView.as_view(), name="admin-vendor-moderate"),

    path("<slug:slug>/", VendorDetailAPIView.as_view(), name="vendor-detail"),
]