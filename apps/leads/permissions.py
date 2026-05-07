from rest_framework.permissions import BasePermission


class IsLeadVendorOwner(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and obj.vendor.owner_id == request.user.id
        )