from django.db.models import QuerySet

from apps.planner.models import BudgetItem, ChecklistItem, EventPlan, Guest, TimelineItem


def event_plan_user_list(user) -> QuerySet[EventPlan]:
    return (
        EventPlan.objects.filter(owner=user)
        .select_related("city", "category")
        .prefetch_related(
            "checklist_items",
            "budget_items",
            "guests",
            "timeline_items",
        )
        .order_by("-created_at")
    )


def event_plan_user_get(user, plan_id: str) -> EventPlan:
    return event_plan_user_list(user).get(id=plan_id)


def checklist_item_user_list(user, plan_id: str) -> QuerySet[ChecklistItem]:
    return ChecklistItem.objects.filter(
        plan_id=plan_id,
        plan__owner=user,
    ).order_by("ordering", "created_at")


def checklist_item_user_get(user, item_id: str) -> ChecklistItem:
    return ChecklistItem.objects.get(
        id=item_id,
        plan__owner=user,
    )


def budget_item_user_list(user, plan_id: str) -> QuerySet[BudgetItem]:
    return BudgetItem.objects.filter(
        plan_id=plan_id,
        plan__owner=user,
    ).order_by("-created_at")


def budget_item_user_get(user, item_id: str) -> BudgetItem:
    return BudgetItem.objects.get(
        id=item_id,
        plan__owner=user,
    )


def guest_user_list(user, plan_id: str) -> QuerySet[Guest]:
    return Guest.objects.filter(
        plan_id=plan_id,
        plan__owner=user,
    ).order_by("full_name")


def guest_user_get(user, guest_id: str) -> Guest:
    return Guest.objects.get(
        id=guest_id,
        plan__owner=user,
    )


def timeline_item_user_list(user, plan_id: str) -> QuerySet[TimelineItem]:
    return TimelineItem.objects.filter(
        plan_id=plan_id,
        plan__owner=user,
    ).order_by("starts_at", "ordering")


def timeline_item_user_get(user, item_id: str) -> TimelineItem:
    return TimelineItem.objects.get(
        id=item_id,
        plan__owner=user,
    )