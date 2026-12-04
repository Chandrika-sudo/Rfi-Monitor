import pytest
from apps.rfi.models import Reservation
from tests.test_concurrency import post_action, run_race

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def test_concurrent_short_gap_submissions_reserve_once(world, make_rfi):
    make_rfi(1000, 1200, status="APPROVED")
    make_rfi(1250, 1450, status="APPROVED")
    rows = [make_rfi(1200, 1250), make_rfi(1200, 1250)]
    results = run_race([post_action(world.contractor, f"/api/v1/rfis/{row.id}/submit/", {"version": row.version})
                        for row in rows])
    assert sorted(status for status, data in results) == [200, 409]
    assert Reservation.objects.filter(start=1200, end=1250).count() == 1
