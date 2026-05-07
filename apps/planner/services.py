
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum

from apps.planner.models import BudgetItem, ChecklistItem, EventPlan, Guest, TimelineItem


def recalculate_plan_budget(*, plan: EventPlan) -> None:
    total = (
        BudgetItem.objects.filter(plan=plan).aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )
    paid = (
        BudgetItem.objects.filter(plan=plan, is_paid=True).aggregate(total=Sum("amount"))["total"]
        or Decimal("0.00")
    )

    EventPlan.objects.filter(id=plan.id).update(
        budget_total=total,
        budget_paid=paid,
    )


@transaction.atomic
def create_event_plan(*, user, data: dict) -> EventPlan:
    plan = EventPlan(
        owner=user,
        **data,
    )
    plan.full_clean()
    plan.save()
    return plan


@transaction.atomic
def update_event_plan(*, plan: EventPlan, data: dict) -> EventPlan:
    for field, value in data.items():
        setattr(plan, field, value)

    plan.full_clean()
    plan.save()
    return plan


@transaction.atomic
def delete_event_plan(*, plan: EventPlan) -> None:
    plan.delete()


@transaction.atomic
def create_checklist_item(*, plan: EventPlan, data: dict) -> ChecklistItem:
    item = ChecklistItem(
        plan=plan,
        **data,
    )
    item.full_clean()
    item.save()
    return item


@transaction.atomic
def update_checklist_item(*, item: ChecklistItem, data: dict) -> ChecklistItem:
    for field, value in data.items():
        setattr(item, field, value)

    item.full_clean()
    item.save()
    return item


@transaction.atomic
def delete_checklist_item(*, item: ChecklistItem) -> None:
    item.delete()


@transaction.atomic
def create_budget_item(*, plan: EventPlan, data: dict) -> BudgetItem:
    item = BudgetItem(
        plan=plan,
        **data,
    )
    item.full_clean()
    item.save()

    recalculate_plan_budget(plan=plan)

    return item


@transaction.atomic
def update_budget_item(*, item: BudgetItem, data: dict) -> BudgetItem:
    for field, value in data.items():
        setattr(item, field, value)

    item.full_clean()
    item.save()

    recalculate_plan_budget(plan=item.plan)

    return item


@transaction.atomic
def delete_budget_item(*, item: BudgetItem) -> None:
    plan = item.plan
    item.delete()
    recalculate_plan_budget(plan=plan)


@transaction.atomic
def create_guest(*, plan: EventPlan, data: dict) -> Guest:
    item = Guest(
        plan=plan,
        **data,
    )
    item.full_clean()
    item.save()
    return item


@transaction.atomic
def update_guest(*, guest: Guest, data: dict) -> Guest:
    for field, value in data.items():
        setattr(guest, field, value)

    guest.full_clean()
    guest.save()
    return guest


@transaction.atomic
def delete_guest(*, guest: Guest) -> None:
    guest.delete()


@transaction.atomic
def create_timeline_item(*, plan: EventPlan, data: dict) -> TimelineItem:
    if data.get("ends_at") and data["ends_at"] < data["starts_at"]:
        raise ValidationError("ends_at cannot be earlier than starts_at.")

    item = TimelineItem(
        plan=plan,
        **data,
    )
    item.full_clean()
    item.save()
    return item


@transaction.atomic
def update_timeline_item(*, item: TimelineItem, data: dict) -> TimelineItem:
    for field, value in data.items():
        setattr(item, field, value)

    if item.ends_at and item.ends_at < item.starts_at:
        raise ValidationError("ends_at cannot be earlier than starts_at.")

    item.full_clean()
    item.save()
    return item


@transaction.atomic
def delete_timeline_item(*, item: TimelineItem) -> None:
    item.delete()