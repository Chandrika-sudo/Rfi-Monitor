import json
from django.core.serializers.json import DjangoJSONEncoder
from apps.audit.models import AuditLog

def snapshot(entity):
    values = {field.attname: getattr(entity, field.attname)
              for field in entity._meta.concrete_fields
              if field.name not in {"password", "last_login"} and not field.generated}
    return json.loads(json.dumps(values, cls=DjangoJSONEncoder))


def record(user, action, entity, previous=None, package=None):
    return AuditLog.objects.create(user=user, action=action, entity_type=entity._meta.label,
                                   entity_id=str(entity.pk), previous=previous or {},
                                   current={} if action in {"delete", "delete_plan", "release_rejected_range"}
                                   else snapshot(entity), package=package)
