from django.urls import path

from apps.leads.views import (
    LeadWhatsAppCreateAPIView,
    MyVendorLeadDetailAPIView,
    MyVendorLeadListAPIView,
)


urlpatterns = [
    path("whatsapp/", LeadWhatsAppCreateAPIView.as_view(), name="lead-whatsapp-create"),
    path("me/", MyVendorLeadListAPIView.as_view(), name="my-vendor-lead-list"),
    path("me/<uuid:lead_id>/", MyVendorLeadDetailAPIView.as_view(), name="my-vendor-lead-detail"),
]