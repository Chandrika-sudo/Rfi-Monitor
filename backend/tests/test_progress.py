from datetime import date, timedelta
from types import SimpleNamespace
import pytest
from django.utils import timezone
from apps.progress.alerts import overdue_inspections, stuck_stretches
from apps.progress.calculations import layer_progress, package_progress
from apps.progress.delay import delay_days, planned_at
from apps.progress.dates import day_time
from apps.progress.timeline import get_timeline
from apps.rfi.query import visible_rfis
from apps.rfi.services.workflow import reject_rfi

pytestmark = pytest.mark.django_db


def plan(month, metres):
    return SimpleNamespace(month=date.fromisoformat(month + "-01"), planned_metres=metres)


def test_delay_linear_interpolation_and_cap():
    plans = [plan("2026-01", 3100), plan("2026-02", 2800)]
    assert planned_at(plans, day_time(date(2026, 1, 16))) == 1500
    assert delay_days(plans, 1500, date(2026, 1, 30)) == 15
    assert delay_days(plans, 3100, date(2026, 1, 30)) == 0
    assert delay_days(plans, 3100, date(2026, 4, 1)) == 28
    assert delay_days([], 0, date(2026, 1, 30)) is None
    assert delay_days([plan("2026-01", 0)], 0, date(2026, 1, 30)) is None
    assert delay_days(plans, 0, date(2025, 12, 1)) == 0


def test_delay_gap_uses_earliest_date():
    plans = [plan("2026-01", 3100), plan("2026-03", 3100)]
    assert delay_days(plans, 3100, date(2026, 3, 9)) == 37
    assert delay_days(plans, 0, date(2026, 1, 15)) == 15


def test_only_approved_and_historical_actuals(world, make_rfi):
    make_rfi(0, 500, status="APPROVED", age_days=45)
    make_rfi(500, 1000, status="INSPECTED")
    make_rfi(1000, 1500, status="SUBMITTED")
    today = timezone.localdate()
    assert layer_progress(world.package, world.layers[0], today)["actual_metres"] == 500
    assert layer_progress(world.package, world.layers[0], today)["completion_percent"] == 2.5
    assert layer_progress(world.package, world.layers[0], today - timedelta(days=60))["actual_metres"] == 0
    assert package_progress(world.package, today)["actual_layer_km"] == 0.5
    assert get_timeline(world.package, world.layers[0], today)[-1]["actual_km"] == 0.5


def test_stuck_subtracts_started_even_when_rejected(world, make_rfi):
    make_rfi(0, 1000, status="APPROVED", age_days=40)
    upper = make_rfi(200, 500, world.layers[1], "INSPECTED")
    reject_rfi(world.engineer, upper.id, upper.version, "Correction")
    make_rfi(700, 900, world.layers[1], "SUBMITTED")
    result = stuck_stretches([world.package])
    assert [(row["start"], row["end"]) for row in result] == [(0, 200), (500, 700), (900, 1000)]
    assert not stuck_stretches([world.package], timezone.now() - timedelta(days=20))


def test_inspection_timer_is_not_reset_by_schedule(world, make_rfi):
    overdue = make_rfi(0, 500, status="SCHEDULED", age_days=3)
    make_rfi(500, 1000, status="INSPECTED", age_days=3)
    make_rfi(1000, 1500, status="SUBMITTED", age_days=1)
    result = overdue_inspections(visible_rfis(world.engineer))
    assert [row["id"] for row in result] == [overdue.id]
    assert result[0]["duration_hours"] >= 72


@pytest.mark.parametrize("endpoint", ["summary", "layers", "strip", "timeline",
                                      "stuck-stretches", "overdue-inspections"])
def test_progress_endpoints_scope(world, make_rfi, client_for, endpoint):
    make_rfi(status="APPROVED")
    response = client_for(world.engineer).get(f"/api/v1/progress/{endpoint}/", {"package": world.second.id})
    assert response.status_code == 200 and response.data["count"] == 0
