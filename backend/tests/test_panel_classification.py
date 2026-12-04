import pytest
from django.db import connection
from django.db.migrations.executor import MigrationExecutor

pytestmark = pytest.mark.django_db(transaction=True)


def test_legacy_classification_requires_matching_immutable_audit_evidence():
    executor = MigrationExecutor(connection)
    latest = executor.loader.graph.leaf_nodes()
    target = [("packages", "0004_package_archived_at_package_archived_by_package_kind_and_more"),
              ("audit", "0002_immutable")]
    try:
        executor.migrate(target)
        apps = executor.loader.project_state(target).apps
        Package = apps.get_model("packages", "Package")
        State = apps.get_model("packages", "DemoState")
        User = apps.get_model("accounts", "User")
        Audit = apps.get_model("audit", "AuditLog")
        admin = User.objects.create(username="legacy-admin", role="ADMIN", is_active=True)
        ordinary = [Package.objects.create(code=f"PKG-{index}", name="Ordinary") for index in range(1, 4)]
        impostor = Package.objects.create(code="PKG-PANEL-UNVERIFIED", name="Ordinary project")
        panels = [Package.objects.create(code=f"PKG-PANEL-{index}", name="Legacy panel") for index in (1, 2)]
        State.objects.create(name="panel", package=panels[-1])
        for package in [*panels, ordinary[0]]:
            Audit.objects.create(user=admin, package=package, action="seed_create", entity_type="packages.Package",
                entity_id=str(package.id), current={"code": package.code})
        for package in [*panels, impostor, ordinary[0]]:
            Audit.objects.create(user=admin, package=package, action="reset_panel", entity_type="packages.DemoState", entity_id="panel",
                previous={"name": "panel", "package_id": ordinary[0].id}, current={"name": "panel", "package_id": package.id})
        executor = MigrationExecutor(connection)
        executor.migrate(latest)
        from apps.packages.models import Package as CurrentPackage
        assert CurrentPackage.objects.get(pk=panels[0].id).archived_at is not None
        active = CurrentPackage.objects.get(pk=panels[1].id)
        assert active.kind == "PANEL" and active.archived_at is None
        assert CurrentPackage.objects.get(pk=impostor.id).kind == "REGULAR"
        assert not CurrentPackage.objects.filter(pk__in=[row.id for row in ordinary], archived_at__isnull=False).exists()
    finally:
        MigrationExecutor(connection).migrate(latest)
