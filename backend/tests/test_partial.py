import pytest
from rest_framework.exceptions import ValidationError
from django.utils import timezone
from apps.progress.calculations import layer_progress
from apps.rfi.models import ApprovedSegment, Reservation, Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import edit_draft
from apps.rfi.services.workflow import submit_rfi
from apps.common.errors import Conflict

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("start,end,rejected", [
    (10000, 10300, [(10300, 10500)]),
    (10200, 10500, [(10000, 10200)]),
    (10100, 10400, [(10000, 10100), (10400, 10500)]),
])
def test_partial_partition(world, make_rfi, start, end, rejected):
    for layer in world.layers[:3]:
        make_rfi(10000, 10500, layer, "APPROVED")
    row = make_rfi(10000, 10500, world.layers[3], "INSPECTED")
    result = approve_rfi(world.engineer, row.id, row.version, start, end, "Repair rejected portions")
    assert result.status == "PARTLY_APPROVED"
    children = list(result.children.order_by("revision"))
    assert [(child.start, child.end) for child in children] == rejected
    assert [child.revision for child in children] == list(range(1, len(children) + 1))
    assert layer_progress(world.package, world.layers[3], timezone.localdate())["actual_km"] == 0.3
    for child in children:
        submit_rfi(world.contractor, child.id, child.version)
    assert Reservation.objects.filter(layer=world.layers[3]).count() == 1 + len(rejected)


@pytest.mark.parametrize("start,end,reason", [(-1, 200, "Bad"), (200, 600, "Bad"),
    (200, 200, "Bad"), (300, 200, "Bad"), (0, 500, "Bad"), (0, 200, "")])
def test_invalid_partial_is_atomic(world, make_rfi, start, end, reason):
    row = make_rfi(status="INSPECTED")
    with pytest.raises(ValidationError):
        approve_rfi(world.engineer, row.id, row.version, start, end, reason)
    assert not ApprovedSegment.objects.exists()
    assert Revision.objects.count() == 1
    assert Reservation.objects.get().end == 500
    assert Revision.objects.get().status == "INSPECTED"


def test_approved_portion_cannot_be_resubmitted(world, make_rfi):
    row = make_rfi(status="INSPECTED")
    result = approve_rfi(world.engineer, row.id, row.version, 100, 400, "Repair")
    child = result.children.first()
    with pytest.raises(ValidationError):
        edit_draft(world.contractor, child.id, child.version, start=100, end=400)
    duplicate = make_rfi(100, 400)
    with pytest.raises(Conflict):
        submit_rfi(world.contractor, duplicate.id, duplicate.version)
