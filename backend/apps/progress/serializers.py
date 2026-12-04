from rest_framework import serializers
from apps.common.serializers import StrictFields
from apps.packages.models import Layer, Package
from .models import MonthlyPlan
from .plan_import import parse_km, parse_month


class PlanSerializer(serializers.ModelSerializer):
    planned_km = serializers.SerializerMethodField()

    class Meta:
        model = MonthlyPlan
        fields = ["id", "package", "layer", "month", "planned_metres", "planned_km"]
        read_only_fields = fields

    def get_planned_km(self, obj) -> float:
        return obj.planned_metres / 1000


class PlanInput(StrictFields, serializers.Serializer):
    package = serializers.PrimaryKeyRelatedField(queryset=Package.objects.all())
    layer = serializers.PrimaryKeyRelatedField(queryset=Layer.objects.all())
    month = serializers.CharField()
    planned_km = serializers.DecimalField(max_digits=5, decimal_places=3, min_value=0, max_value=20)

    def validate(self, data):
        data["month"] = parse_month(data["month"])
        data["planned_metres"] = parse_km(data.pop("planned_km"))
        return data


class PlanEdit(StrictFields, serializers.Serializer):
    month = serializers.CharField(required=False)
    planned_km = serializers.DecimalField(max_digits=5, decimal_places=3, min_value=0,
                                          max_value=20, required=False)

    def validate(self, data):
        if "month" in data:
            data["month"] = parse_month(data["month"])
        if "planned_km" in data:
            data["planned_metres"] = parse_km(data.pop("planned_km"))
        return data


class PlanUpload(StrictFields, serializers.Serializer):
    file = serializers.FileField()


class ProgressQuery(serializers.Serializer):
    package = serializers.IntegerField(min_value=1, required=False)
    layer = serializers.IntegerField(min_value=1, required=False)
    report_date = serializers.DateField(required=False)


class ReportSerializer(serializers.Serializer):
    results = serializers.ListField(child=serializers.DictField())
