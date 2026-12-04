import pytest
from apps.common.errors import Conflict, CoverageError
from apps.packages.models import Membership
from apps.rfi.minimum import MinimumLengthError
from apps.rfi.services.drafts import create_rfi
from apps.rfi.services.workflow import reject_rfi, submit_rfi

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("side", ["before", "after"])
def test_missing_approved_boundary_is_not_a_gap(world, make_rfi, side):
    start, end = (1000, 1200) if side == "after" else (1250, 1450)
    make_rfi(start, end, status="APPROVED")
    row = make_rfi(1200, 1250)
    with pytest.raises(MinimumLengthError):
        submit_rfi(world.contractor, row.id, row.version)


@pytest.mark.parametrize("status", ["DRAFT", "SUBMITTED", "SCHEDULED", "INSPECTED", "REJECTED"])
def test_only_approved_boundaries_count(world, make_rfi, status):
    for start, end in [(1000, 1200), (1250, 1450)]:
        row = make_rfi(start, end, status="INSPECTED" if status == "REJECTED" else status)
        if status == "REJECTED":
            reject_rfi(world.engineer, row.id, row.version, "Repair")
    row = make_rfi(1200, 1250)
    with pytest.raises(MinimumLengthError):
        submit_rfi(world.contractor, row.id, row.version)


@pytest.mark.parametrize("scope", ["package", "layer"])
def test_boundaries_must_match_package_and_layer(world, make_rfi, scope):
    for start, end in [(1000, 1200), (1250, 1450)]:
        make_rfi(start, end, status="APPROVED")
    if scope == "package":
        Membership.objects.create(user=world.contractor, package=world.second)
        row = create_rfi(world.contractor, world.second, world.layers[0], 1200, 1250)
    else:
        make_rfi(1200, 1250, status="APPROVED")
        row = make_rfi(1200, 1250, world.layers[1])
    with pytest.raises(MinimumLengthError):
        submit_rfi(world.contractor, row.id, row.version)


def test_gap_does_not_bypass_predecessor_coverage(world, make_rfi):
    make_rfi(1000, 1200, status="APPROVED")
    make_rfi(1250, 1450, status="APPROVED")
    make_rfi(1000, 1200, world.layers[1], "APPROVED")
    make_rfi(1250, 1450, world.layers[1], "APPROVED")
    row = make_rfi(1200, 1250, world.layers[1])
    with pytest.raises(CoverageError):
        submit_rfi(world.contractor, row.id, row.version)


def test_qualifying_gap_still_respects_active_reservation(world, make_rfi):
    make_rfi(1000, 1200, status="APPROVED")
    make_rfi(1250, 1450, status="APPROVED")
    make_rfi(1200, 1250, status="SUBMITTED")
    row = make_rfi(1200, 1250)
    with pytest.raises(Conflict):
        submit_rfi(world.contractor, row.id, row.version)
