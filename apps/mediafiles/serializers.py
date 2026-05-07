from rest_framework import serializers

from apps.mediafiles.models import MediaFile, MediaFilePurpose, MediaFileStatus


class MediaFileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()
    vendor_id = serializers.UUIDField(
        required=False,
        allow_null=True,
    )
    purpose = serializers.ChoiceField(
        choices=MediaFilePurpose.choices,
        default=MediaFilePurpose.OTHER,
    )
    alt_text = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    ordering = serializers.IntegerField(
        required=False,
        min_value=0,
        default=0,
    )
    is_public = serializers.BooleanField(
        required=False,
        default=True,
    )


class MediaFileUpdateSerializer(serializers.Serializer):
    purpose = serializers.ChoiceField(
        choices=MediaFilePurpose.choices,
        required=False,
    )
    alt_text = serializers.CharField(
        max_length=255,
        required=False,
        allow_blank=True,
    )
    ordering = serializers.IntegerField(
        required=False,
        min_value=0,
    )
    is_public = serializers.BooleanField(
        required=False,
    )


class MediaFileModerationSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            MediaFileStatus.APPROVED,
            MediaFileStatus.REJECTED,
            MediaFileStatus.HIDDEN,
        ],
    )
    rejection_reason = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=3000,
    )


class MediaFileSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()

    class Meta:
        model = MediaFile
        fields = (
            "id",
            "vendor",
            "file",
            "file_url",
            "original_name",
            "mime_type",
            "size_bytes",
            "file_type",
            "purpose",
            "status",
            "width",
            "height",
            "alt_text",
            "ordering",
            "is_public",
            "rejection_reason",
            "created_at",
            "updated_at",
        )
        read_only_fields = (
            "id",
            "file",
            "file_url",
            "original_name",
            "mime_type",
            "size_bytes",
            "file_type",
            "status",
            "width",
            "height",
            "rejection_reason",
            "created_at",
            "updated_at",
        )

    def get_file_url(self, obj: MediaFile) -> str:
        request = self.context.get("request")

        if not obj.file:
            return ""

        if request:
            return request.build_absolute_uri(obj.file.url)

        return obj.file.url