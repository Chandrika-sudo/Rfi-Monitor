from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from apps.common.serializers import ChainageField, StrictFields
from apps.packages.models import Layer, Package
from .models import Inspection, Revision
from .intervals import format_chainage


class InspectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inspection
        fields = ["engineer", "scheduled_at", "inspected_at", "notes"]


class RevisionSerializer(serializers.ModelSerializer):
    number = serializers.CharField(read_only=True)
    package = serializers.IntegerField(source="rfi.package_id")
    layer = serializers.IntegerField(source="rfi.layer_id")
    owner = serializers.IntegerField(source="rfi.owner_id")
    company = serializers.IntegerField(source="rfi.company_id")
    original_id = serializers.IntegerField(source="rfi_id")
    inspection = InspectionSerializer(read_only=True)
    start_display = serializers.SerializerMethodField()
    end_display = serializers.SerializerMethodField()

    class Meta:
        model = Revision
        fields = ["id", "original_id", "number", "revision", "parent", "package", "layer", "owner",
                  "company", "start", "end", "start_display", "end_display", "status", "version",
                  "notes", "reason", "submitted_at", "decided_at", "created_at", "updated_at", "inspection",
                  "deleted_at", "deleted_by"]
        read_only_fields = fields

    @extend_schema_field(str)
    def get_start_display(self, obj):
        return format_chainage(obj.start)

    @extend_schema_field(str)
    def get_end_display(self, obj):
        return format_chainage(obj.end)


class DraftSerializer(StrictFields, serializers.Serializer):
    package = serializers.PrimaryKeyRelatedField(queryset=Package.objects.all())
    layer = serializers.PrimaryKeyRelatedField(queryset=Layer.objects.all())
    start = ChainageField()
    end = ChainageField()
    notes = serializers.CharField(required=False, allow_blank=True, max_length=5000)


class VersionSerializer(StrictFields, serializers.Serializer):
    version = serializers.IntegerField(min_value=1)


class EditSerializer(VersionSerializer):
    start = ChainageField(required=False)
    end = ChainageField(required=False)
    notes = serializers.CharField(required=False, allow_blank=True, max_length=5000)


class ScheduleSerializer(VersionSerializer):
    scheduled_at = serializers.DateTimeField()


class InspectSerializer(VersionSerializer):
    notes = serializers.CharField(required=False, allow_blank=True, max_length=5000)


class RejectSerializer(VersionSerializer):
    reason = serializers.CharField(max_length=2000, allow_blank=False)


class PartialSerializer(RejectSerializer):
    start = ChainageField()
    end = ChainageField()
