import pytest
from rest_framework.exceptions import ValidationError
from apps.common.errors import Conflict, CoverageError
from apps.rfi.models import ApprovedSegment, Reservation, Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import edit_draft
from apps.rfi.services.workflow import reject_rfi, resubmit_rfi, submit_rfi

pytestmark = pytest.mark.django_db


def test_full_workflow(world, make_rfi):
    row = make_rfi(status="INSPECTED")
    approved = approve_rfi(world.engineer, row.id, row.version)
    assert approved.status == "APPROVED"
    assert ApprovedSegment.objects.count() == 1
    assert Reservation.objects.get().span.lower == 0
    with pytest.raises(Conflict):
        approve_rfi(world.engineer2, row.id, row.version)
    with pytest.raises(ValidationError):
        edit_draft(world.contractor, row.id, approved.version, notes="Change")


def test_draft_edit_and_no_reservation(world, make_rfi):
    row = make_rfi()
    make_rfi()
    assert not Reservation.objects.exists()
    changed = edit_draft(world.contractor, row.id, row.version, start=100, notes="Corrected")
    assert changed.start == 100
    assert changed.version == row.version + 1


def test_reject_and_new_revision(world, make_rfi):
    row = make_rfi(status="INSPECTED")
    with pytest.raises(ValidationError):
        reject_rfi(world.engineer, row.id, row.version, " ")
    rejected = reject_rfi(world.engineer, row.id, row.version, "Density failure")
    assert not Reservation.objects.exists()
    child = resubmit_rfi(world.contractor, row.id, rejected.version)
    assert child.number == row.number + "/R1"
    assert child.status == "DRAFT" and child.parent_id == row.id
    assert submit_rfi(world.contractor, child.id, child.version).status == "SUBMITTED"
    assert Revision.objects.get(pk=row.id).reason == "Density failure"
    with pytest.raises(Conflict):
        resubmit_rfi(world.contractor, row.id, rejected.version + 1)


def test_adjacent_and_overlapping_submission(world, make_rfi):
    first = make_rfi(0, 500, status="SUBMITTED")
    assert make_rfi(500, 1000, status="SUBMITTED").status == "SUBMITTED"
    duplicate = make_rfi(499, 600)
    with pytest.raises(Conflict):
        submit_rfi(world.contractor, duplicate.id, duplicate.version)
    assert Reservation.objects.count() == 2


def test_layer_order_and_structured_missing(world, make_rfi):
    for layer in world.layers[:2]:
        make_rfi(10000, 11000, layer, "APPROVED")
    make_rfi(10000, 10500, world.layers[2], "APPROVED")
    make_rfi(10700, 11000, world.layers[2], "APPROVED")
    request = make_rfi(10000, 11000, world.layers[3])
    with pytest.raises(CoverageError) as error:
        submit_rfi(world.contractor, request.id, request.version)
    assert error.value.detail["message"] == "GSB not approved on 10+500 to 10+700."
    assert str(error.value.detail["missing_ranges"][0]["start"]) == "10500"
    assert Revision.objects.get(pk=request.id).status == "DRAFT"


def test_multiple_adjacent_lower_ranges(world, make_rfi):
    make_rfi(0, 200, status="APPROVED")
    make_rfi(200, 500, status="APPROVED")
    assert make_rfi(0, 500, world.layers[1], "SUBMITTED").status == "SUBMITTED"
