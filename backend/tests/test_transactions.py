from unittest.mock import patch
import pytest
from apps.audit.models import AuditLog
from apps.rfi.models import ApprovedSegment, Reservation, Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import new_revision

pytestmark = pytest.mark.django_db


def test_middle_split_failure_rolls_back_all_changes(world, make_rfi):
    row = make_rfi(status="INSPECTED")
    count = AuditLog.objects.count()

    def fail_second(user, parent, start, end):
        if start == 400:
            raise RuntimeError("Simulated storage failure")
        return new_revision(user, parent, start, end)

    with patch("apps.rfi.services.approval.new_revision", side_effect=fail_second):
        with pytest.raises(RuntimeError):
            approve_rfi(world.engineer, row.id, row.version, 100, 400, "Repair edges")
    assert not ApprovedSegment.objects.exists()
    assert Revision.objects.count() == 1
    assert Revision.objects.get().status == "INSPECTED"
    assert Reservation.objects.get().start == 0
    assert Reservation.objects.get().end == 500
    assert AuditLog.objects.count() == count
    assert row.rfi.next_revision == 1
