from datetime import timedelta
import pytest
from django.utils import timezone
from apps.rfi.models import Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.workflow import (inspect_rfi, reject_rfi, resubmit_rfi, schedule_rfi, submit_rfi)
from rest_framework.exceptions import ValidationError

pytestmark = pytest.mark.django_db
actions = ["submit", "schedule", "inspect", "approve", "reject", "partial", "resubmit"]
expected = {"submit": "DRAFT", "schedule": "SUBMITTED", "inspect": "SCHEDULED",
            "approve": "INSPECTED", "reject": "INSPECTED", "partial": "INSPECTED", "resubmit": "REJECTED"}


def call_action(world, row, action):
    user, engineer = world.contractor, world.engineer
    if action == "submit":
        return submit_rfi(user, row.id, row.version)
    if action == "schedule":
        return schedule_rfi(engineer, row.id, row.version, timezone.now() + timedelta(days=1))
    if action == "inspect":
        return inspect_rfi(engineer, row.id, row.version)
    if action == "approve":
        return approve_rfi(engineer, row.id, row.version)
    if action == "reject":
        return reject_rfi(engineer, row.id, row.version, "Failed")
    if action == "partial":
        return approve_rfi(engineer, row.id, row.version, 0, 200, "Failed rest")
    return resubmit_rfi(user, row.id, row.version)


@pytest.mark.parametrize("state", [value for value in Revision.Status.values])
@pytest.mark.parametrize("action", actions)
def test_state_matrix(world, make_rfi, state, action):
    row = make_rfi(status=state if state not in ["REJECTED", "PARTLY_APPROVED"] else "INSPECTED")
    if state == "REJECTED":
        row = reject_rfi(world.engineer, row.id, row.version, "Failed")
    if state == "PARTLY_APPROVED":
        row = approve_rfi(world.engineer, row.id, row.version, 200, 400, "Failed rest")
    if expected[action] == state:
        call_action(world, row, action)
    else:
        with pytest.raises(ValidationError):
            call_action(world, row, action)


def test_schedule_in_past(world, make_rfi):
    row = make_rfi(status="SUBMITTED")
    with pytest.raises(ValidationError):
        schedule_rfi(world.engineer, row.id, row.version, timezone.now() - timedelta(days=1))
