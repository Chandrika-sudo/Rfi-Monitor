from datetime import timedelta
import pytest
from django.utils import timezone
from apps.rfi.minimum import MIN_RFI_LENGTH
from apps.rfi.models import ApprovedSegment, Reservation, Revision
from apps.rfi.services.drafts import edit_draft

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("length", [1, 50, 75, 99, 100, 101, 500])
def test_minimum_length_and_structured_submission_error(world, make_rfi, client_for, length):
    row = make_rfi(1000, 1000 + length)
    assert row.status == "DRAFT" and not Reservation.objects.exists()
    response = client_for(world.contractor).post(f"/api/v1/rfis/{row.id}/submit/", {"version": row.version})
    assert response.status_code == (200 if length >= MIN_RFI_LENGTH else 400)
    if length < MIN_RFI_LENGTH:
        error = response.data["error"]
        assert error["code"] == "minimum_length"
        assert error["details"]["requested_length"] == length
        assert error["details"]["minimum_length"] == MIN_RFI_LENGTH
        assert error["details"]["message"] == "An RFI must cover at least 100 metres unless it fills a gap between approved stretches."
        row.refresh_from_db()
        assert row.status == "DRAFT" and row.version == 1 and not Reservation.objects.exists()


@pytest.mark.parametrize("gap", [1, 50, 99])
def test_complete_short_gap_with_merged_approved_boundaries(world, make_rfi, client_for, gap):
    make_rfi(1000, 1100, status="APPROVED")
    make_rfi(1100, 1200, status="APPROVED")
    make_rfi(1200 + gap, 1400 + gap, status="APPROVED")
    row = make_rfi(1200, 1200 + gap)
    assert client_for(world.contractor).post(f"/api/v1/rfis/{row.id}/submit/", {"version": 1}).status_code == 200


@pytest.mark.parametrize("start,end,right", [(1201, 1249, 1250), (1200, 1249, 1250),
    (1201, 1250, 1250), (1200, 1275, 1300), (1200, 1275, 1500), (1190, 1250, 1250)])
def test_partial_large_or_overlapping_gap_is_ineligible(world, make_rfi, client_for, start, end, right):
    make_rfi(1000, 1200, status="APPROVED")
    make_rfi(right, right + 200, status="APPROVED")
    row = make_rfi(start, end)
    response = client_for(world.contractor).post(f"/api/v1/rfis/{row.id}/submit/", {"version": 1})
    assert response.status_code == 400 and response.data["error"]["code"] == "minimum_length"


def test_draft_changes_are_revalidated_and_policy_is_server_defined(world, make_rfi, client_for):
    row = make_rfi(1000, 1100)
    row = edit_draft(world.contractor, row.id, row.version, end=1099)
    client = client_for(world.contractor)
    assert client.post(f"/api/v1/rfis/{row.id}/submit/", {"version": row.version}).status_code == 400
    row = edit_draft(world.contractor, row.id, row.version, end=1100)
    assert client.post(f"/api/v1/rfis/{row.id}/submit/", {"version": row.version}).status_code == 200
    assert client.get("/api/v1/auth/me/").data["minimum_rfi_length"] == MIN_RFI_LENGTH


@pytest.mark.parametrize("start,end", [(1000, 1000), (1100, 1000)])
def test_invalid_short_ranges_keep_base_validation(world, client_for, start, end):
    response = client_for(world.contractor).post("/api/v1/rfis/", {
        "package": world.package.id, "layer": world.layers[0].id, "start": start, "end": end})
    assert response.status_code == 400 and not Revision.objects.exists()


def test_exact_50_metre_demo_gap_can_be_approved(world, make_rfi, client_for):
    make_rfi(12000, 12200, status="APPROVED")
    make_rfi(12250, 12450, status="APPROVED")
    contractor = client_for(world.contractor)
    engineer = client_for(world.engineer)
    data = contractor.post("/api/v1/rfis/", {"package": world.package.id, "layer": world.layers[0].id,
        "start": "12+200", "end": "12+250"}, format="json")
    assert data.status_code == 201
    row = data.data
    actions = [(contractor, "submit", {}, "SUBMITTED"),
        (engineer, "schedule", {"scheduled_at": (timezone.now() + timedelta(days=1)).isoformat()}, "SCHEDULED"),
        (engineer, "inspect", {"notes": "Gap inspection passed"}, "INSPECTED"),
        (engineer, "approve", {}, "APPROVED")]
    for client, action, values, status in actions:
        response = client.post(f"/api/v1/rfis/{row['id']}/{action}/", {"version": row["version"], **values}, format="json")
        assert response.status_code == 200, response.data
        row = response.data
        assert row["status"] == status
    segment = ApprovedSegment.objects.get(reservation__revision_id=row["id"])
    assert (segment.reservation.start, segment.reservation.end) == (12200, 12250)
    progress = engineer.get("/api/v1/progress/layers/", {"package": world.package.id, "layer": world.layers[0].id})
    assert progress.data["results"][0]["actual_metres"] == 450
