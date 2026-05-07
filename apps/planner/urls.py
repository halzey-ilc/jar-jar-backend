from django.urls import path

from apps.planner.views import (
    BudgetItemDetailAPIView,
    BudgetItemListCreateAPIView,
    ChecklistItemDetailAPIView,
    ChecklistItemListCreateAPIView,
    EventPlanDetailAPIView,
    EventPlanListCreateAPIView,
    GuestDetailAPIView,
    GuestListCreateAPIView,
    TimelineItemDetailAPIView,
    TimelineItemListCreateAPIView,
)


urlpatterns = [
    path("plans/", EventPlanListCreateAPIView.as_view(), name="event-plan-list-create"),
    path("plans/<uuid:plan_id>/", EventPlanDetailAPIView.as_view(), name="event-plan-detail"),

    path("plans/<uuid:plan_id>/checklist/", ChecklistItemListCreateAPIView.as_view(), name="checklist-list-create"),
    path("checklist/<uuid:item_id>/", ChecklistItemDetailAPIView.as_view(), name="checklist-detail"),

    path("plans/<uuid:plan_id>/budget/", BudgetItemListCreateAPIView.as_view(), name="budget-list-create"),
    path("budget/<uuid:item_id>/", BudgetItemDetailAPIView.as_view(), name="budget-detail"),

    path("plans/<uuid:plan_id>/guests/", GuestListCreateAPIView.as_view(), name="guest-list-create"),
    path("guests/<uuid:guest_id>/", GuestDetailAPIView.as_view(), name="guest-detail"),

    path("plans/<uuid:plan_id>/timeline/", TimelineItemListCreateAPIView.as_view(), name="timeline-list-create"),
    path("timeline/<uuid:item_id>/", TimelineItemDetailAPIView.as_view(), name="timeline-detail"),
]