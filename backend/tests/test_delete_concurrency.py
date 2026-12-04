import pytest
from rest_framework.test import APIClient
from apps.audit.models import AuditLog
from apps.rfi.models import Reservation
from tests.test_concurrency import post_action, run_race

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def delete_action(user, row):
    def action():
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.delete(f"/api/v1/rfis/{row.id}/", {"version": row.version}, format="json")
        return response.status_code, response.data
    return action


def test_submission_and_deletion_cannot_both_succeed(world, make_rfi):
    row = make_rfi()
    results = run_race([delete_action(world.contractor, row), post_action(
        world.contractor, f"/api/v1/rfis/{row.id}/submit/", {"version": row.version})])
    assert sorted(status for status, data in results) == [200, 409]
    row.refresh_from_db()
    assert row.version == 2
    if row.deleted_at:
        assert row.status == "DRAFT" and not Reservation.objects.exists()
    else:
        assert row.status == "SUBMITTED" and Reservation.objects.count() == 1
    assert AuditLog.objects.filter(action="delete_draft").count() == int(row.deleted_at is not None)


def test_simultaneous_deletions_only_write_one_audit_entry(world, make_rfi):
    row = make_rfi()
    results = run_race([delete_action(world.contractor, row), delete_action(world.contractor, row)])
    assert sorted(status for status, data in results) == [200, 409]
    assert AuditLog.objects.filter(action="delete_draft").count() == 1
    row.refresh_from_db()
    assert row.deleted_at is not None and row.version == 2
