from django.db import transaction
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.common.access import require_package
from apps.packages.models import Layer, Package
from apps.rfi.models import RFI


@transaction.atomic
def save_config(user, serializer):
    instance = serializer.instance
    model = serializer.Meta.model
    before = {}
    if instance:
        instance = model.objects.select_for_update().get(pk=instance.pk)
        serializer.instance = instance
        before = snapshot(instance)
    data = serializer.validated_data
    if model == Layer and RFI.objects.exists():
        changed = not instance or any(getattr(instance, key) != data.get(key, getattr(instance, key))
                                       for key in ("code", "position"))
        if changed:
            raise ValidationError("Layer codes and ordering are frozen once RFIs exist.")
    if model == Package and instance and RFI.objects.filter(package=instance).exists():
        if data.get("code", instance.code) != instance.code:
            raise ValidationError("Package codes are frozen once RFIs exist.")
    if model == Package and instance:
        require_package(user, instance)
    if model.__name__ == "Membership":
        package = data.get("package", instance.package if instance else None)
        package = Package.objects.select_for_update().get(pk=package.pk)
        require_package(user, package)
    entity = serializer.save()
    package = entity if model == Package else getattr(entity, "package", None)
    record(user, "update" if instance else "create", entity, before, package)
    return entity


@transaction.atomic
def delete_config(user, instance):
    if instance._meta.model_name != "membership":
        raise ValidationError("Business records are retained. Deactivate users instead of deleting them.")
    package = Package.objects.select_for_update().get(pk=instance.package_id)
    require_package(user, package)
    instance = type(instance).objects.select_for_update().get(pk=instance.pk)
    record(user, "delete", instance, snapshot(instance), instance.package)
    instance.delete()
