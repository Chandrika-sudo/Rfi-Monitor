from rest_framework import serializers
from drf_spectacular.utils import extend_schema_field
from apps.rfi.intervals import parse_chainage


class StrictFields:
    def to_internal_value(self, data):
        unknown = set(data) - {name for name, field in self.fields.items() if not field.read_only}
        if unknown:
            raise serializers.ValidationError({name: "This field cannot be written." for name in unknown})
        return super().to_internal_value(data)


@extend_schema_field({"oneOf": [{"type": "integer", "minimum": 0},
                                 {"type": "string", "pattern": r"^\d+\+\d{3}$"}]})
class ChainageField(serializers.Field):
    def to_internal_value(self, data):
        try:
            return parse_chainage(data)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from exc

    def to_representation(self, value):
        return value
