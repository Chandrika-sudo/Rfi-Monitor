from io import StringIO
import pytest
from django.core.management import call_command
from rest_framework.exceptions import ValidationError
from apps.audit.models import AuditLog
from apps.packages.demo.scenarios import seed_minimum
from apps.packages.models import DemoState, Layer, Package
from apps.rfi.models import ApprovedSegment, Revision

pytestmark = pytest.mark.django_db


def test_seed_idempotent_and_panel_reset(monkeypatch):
    monkeypatch.setenv("DEMO_PASSWORD", "RoadDemo!2026")
    call_command("seed_demo", stdout=StringIO())
    totals = (Package.objects.count(), Revision.objects.count(), AuditLog.objects.count())
    assert totals[0] == 3
    call_command("seed_demo", stdout=StringIO())
    assert totals == (Package.objects.count(), Revision.objects.count(), AuditLog.objects.count())
    old = DemoState.objects.get(name="panel").package_id
    old_approvals = ApprovedSegment.objects.count()
    call_command("reset_panel", stdout=StringIO())
    assert DemoState.objects.get(name="panel").package_id != old
    assert ApprovedSegment.objects.count() == old_approvals + 6
    assert Package.objects.count() == 4
    assert Package.objects.filter(pk=old).exists()
    package = DemoState.objects.get(name="panel").package
    ranges = Revision.objects.filter(rfi__package=package, rfi__layer__code="EMB", start__gte=12000)
    assert sorted(ranges.values_list("start", "end", "status")) == [(12000, 12200, "APPROVED"), (12250, 12450, "APPROVED")]
    count = AuditLog.objects.count()
    with pytest.raises(ValidationError):
        seed_minimum({}, package, Layer.objects.get(code="EMB"))
    assert AuditLog.objects.count() == count
