from rest_framework.permissions import BasePermission


class IsEventPlanOwner(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        plan = getattr(obj, "plan", obj)

        return bool(
            request.user
            and request.user.is_authenticated
            and plan.owner_id == request.user.id
        )