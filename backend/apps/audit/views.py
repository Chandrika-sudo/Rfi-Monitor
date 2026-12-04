from rest_framework import serializers, viewsets
from rest_framework.exceptions import ValidationError
from apps.common.access import AdminOnly
from .models import AuditLog


class AuditSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = ["id", "user", "package", "action", "entity_type", "entity_id", "previous", "current", "timestamp"]
        read_only_fields = fields


class AuditViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditSerializer
    permission_classes = [AdminOnly]

    def get_queryset(self):
        query = AuditLog.objects.all()
        package = self.request.query_params.get("package")
        if package:
            if not package.isdigit():
                raise ValidationError({"package": "Use a numeric package ID."})
            query = query.filter(package_id=package)
        for key in ("entity_type", "entity_id", "action"):
            if self.request.query_params.get(key):
                query = query.filter(**{key: self.request.query_params[key]})
        return query
