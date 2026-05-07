from django.conf import settings
from django.db import models

from apps.catalog.models import Category, City
from apps.common.models import BaseModel


class EventPlanStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    ARCHIVED = "archived", "Archived"


class GuestStatus(models.TextChoices):
    INVITED = "invited", "Invited"
    CONFIRMED = "confirmed", "Confirmed"
    DECLINED = "declined", "Declined"
    MAYBE = "maybe", "Maybe"


class EventPlan(BaseModel):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="event_plans",
    )
    title = models.CharField(
        max_length=255,
    )
    event_type = models.CharField(
        max_length=120,
        blank=True,
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="event_plans",
    )
    city = models.ForeignKey(
        City,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="event_plans",
    )
    event_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
    )
    guests_expected = models.PositiveIntegerField(
        null=True,
        blank=True,
    )
    budget_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    budget_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )
    notes = models.TextField(
        blank=True,
    )
    status = models.CharField(
        max_length=20,
        choices=EventPlanStatus.choices,
        default=EventPlanStatus.ACTIVE,
        db_index=True,
    )

    class Meta:
        db_table = "event_plans"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["owner", "event_date"]),
            models.Index(fields=["city", "category"]),
        ]

    def __str__(self) -> str:
        return self.title


class ChecklistItem(BaseModel):
    plan = models.ForeignKey(
        EventPlan,
        on_delete=models.CASCADE,
        related_name="checklist_items",
    )
    title = models.CharField(
        max_length=255,
    )
    description = models.TextField(
        blank=True,
    )
    is_completed = models.BooleanField(
        default=False,
        db_index=True,
    )
    due_date = models.DateField(
        null=True,
        blank=True,
        db_index=True,
    )
    ordering = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        db_table = "checklist_items"
        ordering = ("ordering", "created_at")
        indexes = [
            models.Index(fields=["plan", "is_completed"]),
            models.Index(fields=["plan", "due_date"]),
        ]

    def __str__(self) -> str:
        return self.title


class BudgetItem(BaseModel):
    plan = models.ForeignKey(
        EventPlan,
        on_delete=models.CASCADE,
        related_name="budget_items",
    )
    title = models.CharField(
        max_length=255,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )
    is_paid = models.BooleanField(
        default=False,
        db_index=True,
    )
    notes = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "budget_items"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["plan", "is_paid"]),
        ]

    def __str__(self) -> str:
        return f"{self.title} - {self.amount}"


class Guest(BaseModel):
    plan = models.ForeignKey(
        EventPlan,
        on_delete=models.CASCADE,
        related_name="guests",
    )
    full_name = models.CharField(
        max_length=255,
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
    )
    group_name = models.CharField(
        max_length=120,
        blank=True,
    )
    status = models.CharField(
        max_length=20,
        choices=GuestStatus.choices,
        default=GuestStatus.INVITED,
        db_index=True,
    )
    plus_ones = models.PositiveIntegerField(
        default=0,
    )
    notes = models.TextField(
        blank=True,
    )

    class Meta:
        db_table = "guests"
        ordering = ("full_name",)
        indexes = [
            models.Index(fields=["plan", "status"]),
            models.Index(fields=["plan", "group_name"]),
        ]

    def __str__(self) -> str:
        return self.full_name


class TimelineItem(BaseModel):
    plan = models.ForeignKey(
        EventPlan,
        on_delete=models.CASCADE,
        related_name="timeline_items",
    )
    title = models.CharField(
        max_length=255,
    )
    description = models.TextField(
        blank=True,
    )
    starts_at = models.DateTimeField(
        db_index=True,
    )
    ends_at = models.DateTimeField(
        null=True,
        blank=True,
    )
    location = models.CharField(
        max_length=255,
        blank=True,
    )
    ordering = models.PositiveIntegerField(
        default=0,
        db_index=True,
    )

    class Meta:
        db_table = "timeline_items"
        ordering = ("starts_at", "ordering")
        indexes = [
            models.Index(fields=["plan", "starts_at"]),
        ]

    def __str__(self) -> str:
        return self.title