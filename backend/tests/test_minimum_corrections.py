from datetime import timedelta
import pytest
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.progress.calculations import layer_progress
from apps.rfi.minimum import MinimumLengthError
from apps.rfi.models import Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import edit_draft
from apps.rfi.services.workflow import inspect_rfi, reject_rfi, resubmit_rfi, schedule_rfi, submit_rfi

pytestmark = pytest.mark.django_db


def test_short_approved_portions_and_short_corrections_remain_valid(world, make_rfi):
    row = make_rfi(1000, 1100, status="INSPECTED")
    row = approve_rfi(world.engineer, row.id, row.version, 1010, 1050, "Correct both edges")
    children = list(row.children.order_by("start"))
    assert [(child.start, child.end) for child in children] == [(1000, 1010), (1050, 1100)]
    for child in children:
        submit_rfi(world.contractor, child.id, child.version)
    assert layer_progress(world.package, world.layers[0], timezone.localdate())["actual_metres"] == 40
    short = Revision.objects.get(pk=children[0].id)
    short = schedule_rfi(world.engineer, short.id, short.version, timezone.now() + timedelta(days=1))
    short = inspect_rfi(world.engineer, short.id, short.version)
    short = reject_rfi(world.engineer, short.id, short.version, "Further repair")
    correction = resubmit_rfi(world.contractor, short.id, short.version)
    assert submit_rfi(world.contractor, correction.id, correction.version).status == "SUBMITTED"
    ordinary = make_rfi(1000, 1010)
    with pytest.raises(MinimumLengthError):
        submit_rfi(world.contractor, ordinary.id, ordinary.version)


def test_partial_approvals_are_valid_short_gap_boundaries(world, make_rfi):
    lower = make_rfi(1000, 1200, status="INSPECTED")
    upper = make_rfi(1250, 1450, status="INSPECTED")
    approve_rfi(world.engineer, lower.id, lower.version, 1100, 1200, "Repair")
    approve_rfi(world.engineer, upper.id, upper.version, 1250, 1300, "Repair")
    gap = make_rfi(1200, 1250, status="APPROVED")
    assert gap.status == "APPROVED"
    assert layer_progress(world.package, world.layers[0], timezone.localdate())["actual_metres"] == 200


@pytest.mark.parametrize("shape", ["different_rfi", "wrong_range", "draft_parent"])
def test_fabricated_correction_does_not_bypass_validation(world, make_rfi, shape):
    parent = make_rfi(1000, 1200, status="DRAFT" if shape == "draft_parent" else "INSPECTED")
    if shape != "draft_parent":
        parent = reject_rfi(world.engineer, parent.id, parent.version, "Repair")
    identity = make_rfi(2000, 2200).rfi if shape == "different_rfi" else parent.rfi
    row = Revision.objects.create(rfi=identity, parent=parent, revision=99, start=1000, end=1050)
    with pytest.raises(MinimumLengthError):
        submit_rfi(world.contractor, row.id, row.version)


def test_client_cannot_create_or_modify_correction_identity(world, make_rfi, client_for):
    row = make_rfi(1000, 1200)
    client = client_for(world.contractor)
    for field in ["parent", "revision", "original_id"]:
        assert client.post("/api/v1/rfis/", {"package": world.package.id, "layer": world.layers[0].id,
            "start": 1000, "end": 1050, field: row.id}, format="json").status_code == 400
        assert client.patch(f"/api/v1/rfis/{row.id}/", {"version": 1, field: row.id}, format="json").status_code == 400
    assert client.post(f"/api/v1/rfis/{row.id}/resubmit/", {"version": 1}).status_code == 400


def test_short_correction_keeps_ownership_and_geometry_checks(world, make_rfi, client_for):
    make_rfi(1000, 1200, status="APPROVED")
    row = make_rfi(1000, 1200, world.layers[1], "INSPECTED")
    row = approve_rfi(world.engineer, row.id, row.version, 1000, 1150, "Repair")
    child = row.children.get()
    for actor in [world.peer, world.engineer, world.manager, world.admin]:
        assert client_for(actor).post(f"/api/v1/rfis/{child.id}/submit/", {"version": 1}).status_code in [403, 404]
    with pytest.raises(ValidationError):
        edit_draft(world.contractor, child.id, child.version, end=1199)
    assert submit_rfi(world.contractor, child.id, child.version).status == "SUBMITTED"
