from rest_framework import serializers
from apps.common.serializers import StrictFields
from .models import Layer, Membership, Package


class PackageSerializer(StrictFields, serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = ["id", "code", "name", "start", "end", "kind", "archived_at", "archived_by"]
        read_only_fields = ["kind", "archived_at", "archived_by"]

    def validate(self, data):
        if data.get("start", 0) != 0 or data.get("end", 20000) != 20000:
            raise serializers.ValidationError("Packages cover 0+000 to 20+000.")
        return data


class LayerSerializer(StrictFields, serializers.ModelSerializer):
    class Meta:
        model = Layer
        fields = ["id", "code", "name", "position"]


class MembershipSerializer(StrictFields, serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ["id", "package", "user"]
