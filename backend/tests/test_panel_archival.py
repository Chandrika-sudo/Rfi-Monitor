from io import StringIO
from collections import Counter
from unittest.mock import patch
import pytest
from django.core.management import call_command
from apps.audit.models import AuditLog
from apps.packages.models import DemoState, Membership, Package
from apps.rfi.models import ApprovedSegment, Inspection, Revision
from apps.rfi.services.approval import approve_rfi

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("actor", ["contractor", "engineer1", "manager", "admin"])
def test_repeated_resets_keep_visible_counts_stable(demo, client_for, actor):
    client = client_for(getattr(demo, actor))
    original = demo.package
    packages = client.get("/api/v1/packages/").data["count"]
    rfis = client.get("/api/v1/rfis/").data["count"]
    statuses = Counter(row["status"] for row in client.get("/api/v1/rfis/").data["results"])
    ordinary = list(Package.objects.filter(kind="REGULAR").values())
    for _ in range(3):
        call_command("reset_panel", stdout=StringIO())
        assert Package.objects.filter(kind="PANEL", archived_at__isnull=True).count() == 1
        assert client.get("/api/v1/packages/").data["count"] == packages
        assert client.get("/api/v1/rfis/").data["count"] == rfis
        assert Counter(row["status"] for row in client.get("/api/v1/rfis/").data["results"]) == statuses
        assert list(Package.objects.filter(kind="REGULAR").values()) == ordinary
    original.refresh_from_db()
    assert original.archived_at and original.archived_by_id == demo.admin.id
    assert original.id not in client.get("/api/v1/auth/me/").data["package_ids"]
    assert client.get("/api/v1/rfis/", {"package": original.id}).data["count"] == 0
    assert client.get("/api/v1/plans/", {"package": original.id}).data["count"] == 0
    for endpoint in ["summary", "layers", "timeline", "strip", "stuck-stretches", "overdue-inspections"]:
        assert client.get(f"/api/v1/progress/{endpoint}/", {"package": original.id}).data["count"] == 0
    if actor == "admin":
        memberships = client.get("/api/v1/memberships/").data["results"]
        assert all(row["package"] != original.id for row in memberships)


def test_reset_preserves_history_and_unrelated_prefix_packages(demo):
    old = demo.package
    inspected = Revision.objects.get(rfi__package=old, status="INSPECTED")
    approve_rfi(demo.engineer1, inspected.id, inspected.version, 10000, 10300, "Correct remainder")
    ordinary = Package.objects.create(code="PKG-PANEL-UNRELATED", name="Ordinary customer project")
    revisions = list(Revision.objects.filter(rfi__package=old).values())
    inspections = list(Inspection.objects.filter(revision__rfi__package=old).values())
    approvals = list(ApprovedSegment.objects.filter(reservation__package=old).values())
    audits = list(AuditLog.objects.filter(package=old).values())
    members = list(Membership.objects.filter(package=old).values())
    call_command("reset_panel", stdout=StringIO())
    assert list(Revision.objects.filter(rfi__package=old).values()) == revisions
    assert list(Inspection.objects.filter(revision__rfi__package=old).values()) == inspections
    assert list(ApprovedSegment.objects.filter(reservation__package=old).values()) == approvals
    assert list(Membership.objects.filter(package=old).values()) == members
    assert list(AuditLog.objects.filter(id__in=[row["id"] for row in audits]).values()) == audits
    assert AuditLog.objects.filter(action="archive_demo_package", package=old).count() == 1
    ordinary.refresh_from_db()
    assert ordinary.kind == "REGULAR" and ordinary.archived_at is None


def test_failed_reset_rolls_back_archive_and_new_data(demo):
    count = Package.objects.count()
    audit_count = AuditLog.objects.count()
    with patch("apps.packages.management.commands.reset_panel.seed_panel", side_effect=RuntimeError("Seed failed")):
        with pytest.raises(RuntimeError):
            call_command("reset_panel", stdout=StringIO())
    demo.package.refresh_from_db()
    assert demo.package.archived_at is None
    assert DemoState.objects.get(name="panel").package_id == demo.package.id
    assert Package.objects.count() == count and AuditLog.objects.count() == audit_count
