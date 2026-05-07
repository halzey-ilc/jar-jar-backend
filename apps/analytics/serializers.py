from rest_framework import serializers

from apps.analytics.models import EventLog


class EventLogActorSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    phone = serializers.CharField(allow_null=True)
    email = serializers.EmailField(allow_null=True)
    full_name = serializers.CharField()


class EventLogSerializer(serializers.ModelSerializer):
    actor = serializers.SerializerMethodField()

    class Meta:
        model = EventLog
        fields = (
            "id",
            "actor",
            "event_type",
            "entity_type",
            "entity_id",
            "user_ip",
            "user_agent",
            "path",
            "method",
            "metadata",
            "created_at",
        )

    def get_actor(self, obj: EventLog) -> dict | None:
        if not obj.actor:
            return None

        return {
            "id": obj.actor.id,
            "phone": obj.actor.phone,
            "email": obj.actor.email,
            "full_name": obj.actor.full_name,
        }


class AdminAnalyticsSummarySerializer(serializers.Serializer):
    users = serializers.DictField()
    vendors = serializers.DictField()
    leads = serializers.DictField()
    reviews = serializers.DictField()
    media = serializers.DictField()
    favorites = serializers.DictField()
    events = serializers.SerializerMethodField()

    def get_events(self, obj: dict) -> dict:
        latest = obj["events"]["latest"]

        return {
            "total": obj["events"]["total"],
            "by_type": obj["events"]["by_type"],
            "latest": EventLogSerializer(latest, many=True).data,
        }