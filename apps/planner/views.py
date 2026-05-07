from django.core.exceptions import ObjectDoesNotExist
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.generics import GenericAPIView, ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.planner.filters import (
    BudgetItemFilter,
    ChecklistItemFilter,
    EventPlanFilter,
    GuestFilter,
    TimelineItemFilter,
)
from apps.planner.selectors import (
    budget_item_user_get,
    budget_item_user_list,
    checklist_item_user_get,
    checklist_item_user_list,
    event_plan_user_get,
    event_plan_user_list,
    guest_user_get,
    guest_user_list,
    timeline_item_user_get,
    timeline_item_user_list,
)
from apps.planner.serializers import (
    BudgetItemCreateUpdateSerializer,
    BudgetItemSerializer,
    ChecklistItemCreateUpdateSerializer,
    ChecklistItemSerializer,
    EventPlanCreateUpdateSerializer,
    EventPlanDetailSerializer,
    EventPlanListSerializer,
    GuestCreateUpdateSerializer,
    GuestSerializer,
    TimelineItemCreateUpdateSerializer,
    TimelineItemSerializer,
)
from apps.planner.services import (
    create_budget_item,
    create_checklist_item,
    create_event_plan,
    create_guest,
    create_timeline_item,
    delete_budget_item,
    delete_checklist_item,
    delete_event_plan,
    delete_guest,
    delete_timeline_item,
    update_budget_item,
    update_checklist_item,
    update_event_plan,
    update_guest,
    update_timeline_item,
)


def raise_drf_validation_error(exc: DjangoValidationError) -> None:
    if hasattr(exc, "message_dict"):
        raise ValidationError(exc.message_dict)

    raise ValidationError(exc.messages)


class EventPlanListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = EventPlanFilter
    search_fields = (
        "title",
        "event_type",
        "notes",
        "city__name",
        "category__name",
    )
    ordering_fields = (
        "event_date",
        "created_at",
        "budget_total",
        "status",
    )
    ordering = ("-created_at",)

    def get(self, request, *args, **kwargs):
        queryset = event_plan_user_list(request.user)
        queryset = self.filter_queryset(queryset)
        serializer = EventPlanListSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        serializer = EventPlanCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            plan = create_event_plan(
                user=request.user,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = EventPlanDetailSerializer(plan)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class EventPlanDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return event_plan_user_get(
                user=self.request.user,
                plan_id=self.kwargs["plan_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Event plan not found.") from exc

    def get(self, request, *args, **kwargs):
        plan = self.get_object()
        serializer = EventPlanDetailSerializer(plan)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        plan = self.get_object()

        serializer = EventPlanCreateUpdateSerializer(
            plan,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            plan = update_event_plan(
                plan=plan,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = EventPlanDetailSerializer(plan)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        plan = self.get_object()
        delete_event_plan(plan=plan)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ChecklistItemListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = ChecklistItemFilter
    search_fields = (
        "title",
        "description",
    )
    ordering_fields = (
        "due_date",
        "ordering",
        "created_at",
    )
    ordering = ("ordering", "created_at")

    def get_plan(self):
        try:
            return event_plan_user_get(
                user=self.request.user,
                plan_id=self.kwargs["plan_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Event plan not found.") from exc

    def get(self, request, *args, **kwargs):
        queryset = checklist_item_user_list(request.user, self.kwargs["plan_id"])
        queryset = self.filter_queryset(queryset)
        serializer = ChecklistItemSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        plan = self.get_plan()

        serializer = ChecklistItemCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = create_checklist_item(
                plan=plan,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = ChecklistItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class ChecklistItemDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return checklist_item_user_get(
                user=self.request.user,
                item_id=self.kwargs["item_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Checklist item not found.") from exc

    def patch(self, request, *args, **kwargs):
        item = self.get_object()

        serializer = ChecklistItemCreateUpdateSerializer(
            item,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            item = update_checklist_item(
                item=item,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = ChecklistItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        item = self.get_object()
        delete_checklist_item(item=item)
        return Response(status=status.HTTP_204_NO_CONTENT)


class BudgetItemListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = BudgetItemFilter
    search_fields = (
        "title",
        "notes",
    )
    ordering_fields = (
        "amount",
        "created_at",
    )
    ordering = ("-created_at",)

    def get_plan(self):
        try:
            return event_plan_user_get(
                user=self.request.user,
                plan_id=self.kwargs["plan_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Event plan not found.") from exc

    def get(self, request, *args, **kwargs):
        queryset = budget_item_user_list(request.user, self.kwargs["plan_id"])
        queryset = self.filter_queryset(queryset)
        serializer = BudgetItemSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        plan = self.get_plan()

        serializer = BudgetItemCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = create_budget_item(
                plan=plan,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = BudgetItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class BudgetItemDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return budget_item_user_get(
                user=self.request.user,
                item_id=self.kwargs["item_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Budget item not found.") from exc

    def patch(self, request, *args, **kwargs):
        item = self.get_object()

        serializer = BudgetItemCreateUpdateSerializer(
            item,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            item = update_budget_item(
                item=item,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = BudgetItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        item = self.get_object()
        delete_budget_item(item=item)
        return Response(status=status.HTTP_204_NO_CONTENT)


class GuestListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = GuestFilter
    search_fields = (
        "full_name",
        "phone",
        "group_name",
        "notes",
    )
    ordering_fields = (
        "full_name",
        "created_at",
        "status",
    )
    ordering = ("full_name",)

    def get_plan(self):
        try:
            return event_plan_user_get(
                user=self.request.user,
                plan_id=self.kwargs["plan_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Event plan not found.") from exc

    def get(self, request, *args, **kwargs):
        queryset = guest_user_list(request.user, self.kwargs["plan_id"])
        queryset = self.filter_queryset(queryset)
        serializer = GuestSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        plan = self.get_plan()

        serializer = GuestCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            guest = create_guest(
                plan=plan,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = GuestSerializer(guest)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class GuestDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return guest_user_get(
                user=self.request.user,
                guest_id=self.kwargs["guest_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Guest not found.") from exc

    def patch(self, request, *args, **kwargs):
        guest = self.get_object()

        serializer = GuestCreateUpdateSerializer(
            guest,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            guest = update_guest(
                guest=guest,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = GuestSerializer(guest)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        guest = self.get_object()
        delete_guest(guest=guest)
        return Response(status=status.HTTP_204_NO_CONTENT)


class TimelineItemListCreateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    filterset_class = TimelineItemFilter
    search_fields = (
        "title",
        "description",
        "location",
    )
    ordering_fields = (
        "starts_at",
        "ordering",
        "created_at",
    )
    ordering = ("starts_at", "ordering")

    def get_plan(self):
        try:
            return event_plan_user_get(
                user=self.request.user,
                plan_id=self.kwargs["plan_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Event plan not found.") from exc

    def get(self, request, *args, **kwargs):
        queryset = timeline_item_user_list(request.user, self.kwargs["plan_id"])
        queryset = self.filter_queryset(queryset)
        serializer = TimelineItemSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request, *args, **kwargs):
        plan = self.get_plan()

        serializer = TimelineItemCreateUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            item = create_timeline_item(
                plan=plan,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = TimelineItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED)


class TimelineItemDetailAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get_object(self):
        try:
            return timeline_item_user_get(
                user=self.request.user,
                item_id=self.kwargs["item_id"],
            )
        except ObjectDoesNotExist as exc:
            raise NotFound("Timeline item not found.") from exc

    def patch(self, request, *args, **kwargs):
        item = self.get_object()

        serializer = TimelineItemCreateUpdateSerializer(
            item,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)

        try:
            item = update_timeline_item(
                item=item,
                data=serializer.validated_data,
            )
        except DjangoValidationError as exc:
            raise_drf_validation_error(exc)

        response_serializer = TimelineItemSerializer(item)
        return Response(response_serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, *args, **kwargs):
        item = self.get_object()
        delete_timeline_item(item=item)
        return Response(status=status.HTTP_204_NO_CONTENT)