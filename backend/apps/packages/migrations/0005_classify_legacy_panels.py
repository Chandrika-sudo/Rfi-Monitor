import json
from django.core.serializers.json import DjangoJSONEncoder
from django.db import migrations
from django.utils import timezone


def values(entity):
    data = {field.attname: getattr(entity, field.attname) for field in entity._meta.concrete_fields}
    return json.loads(json.dumps(data, cls=DjangoJSONEncoder))


def classify(apps, schema_editor):
    Package = apps.get_model("packages", "Package")
    State = apps.get_model("packages", "DemoState")
    Audit = apps.get_model("audit", "AuditLog")
    alias = schema_editor.connection.alias
    verified = {}
    markers = Audit.objects.using(alias).filter(action="reset_panel", entity_type="packages.DemoState", entity_id="panel").order_by("id")
    for marker in markers:
        target = marker.current.get("package_id")
        if marker.current.get("name") != "panel" or marker.previous.get("name") != "panel" or target != marker.package_id:
            continue
        package = Package.objects.using(alias).filter(pk=target).exclude(code__in=["PKG-1", "PKG-2", "PKG-3"]).first()
        if package is None or marker.user_id is None:
            continue
        creation = Audit.objects.using(alias).filter(action="seed_create", entity_type="packages.Package",
            entity_id=str(target), package_id=target, user_id=marker.user_id, timestamp__lte=marker.timestamp).first()
        if creation and creation.current.get("code") == package.code:
            verified[target] = (package, marker.user_id)
    state = State.objects.using(alias).filter(name="panel").first()
    if not verified:
        return
    active = state.package_id if state and state.package_id in verified else max(verified)
    instant = timezone.now()
    for target, (package, actor) in verified.items():
        before = values(package)
        package.kind = "PANEL"
        if target != active:
            package.archived_at = instant
            package.archived_by_id = actor
        package.save(using=alias, update_fields=["kind", "archived_at", "archived_by"])
        Audit.objects.using(alias).create(user_id=actor, package_id=target, action="classify_panel_package",
            entity_type="packages.Package", entity_id=str(target), previous=before, current=values(package))
    if state and state.package_id != active:
        before = values(state)
        state.package_id = active
        state.save(using=alias, update_fields=["package"])
        Audit.objects.using(alias).create(user_id=verified[active][1], package_id=active, action="select_classified_panel",
            entity_type="packages.DemoState", entity_id=state.pk, previous=before, current=values(state))


class Migration(migrations.Migration):
    dependencies = [("packages", "0004_package_archived_at_package_archived_by_package_kind_and_more"),
                    ("audit", "0002_immutable")]
    operations = [migrations.RunPython(classify, migrations.RunPython.noop)]
