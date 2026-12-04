import pytest
from django.utils import timezone
from apps.audit.models import AuditLog
from apps.packages.models import Membership
from apps.rfi.models import RFI, Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.workflow import reject_rfi, resubmit_rfi

pytestmark = pytest.mark.django_db


def delete(client, row, version=None):
    return client.delete(f"/api/v1/rfis/{row.id}/", {"version": row.version if version is None else version}, format="json")


def test_delete_original_draft_preserves_number_and_audits(world, make_rfi, client_for):
    row = make_rfi()
    response = delete(client_for(world.contractor), row)
    assert response.status_code == 200
    row.refresh_from_db()
    assert row.deleted_at and row.deleted_by == world.contractor and row.version == 2
    assert response.data["deleted_at"] and response.data["deleted_by"] == world.contractor.id
    assert RFI.objects.filter(pk=row.rfi_id, number=row.number).exists()
    log = AuditLog.objects.get(action="delete_draft", entity_id=str(row.id))
    assert log.user == world.contractor and log.package == world.package
    assert log.previous["deleted_at"] is None and log.previous["version"] == 1
    assert log.current["deleted_by_id"] == world.contractor.id and log.current["version"] == 2
    assert log.current["deleted_at"] and log.timestamp >= row.deleted_at
    assert make_rfi().number != row.number


@pytest.mark.parametrize("actor", ["peer", "other", "engineer", "manager", "admin"])
def test_other_users_cannot_delete(world, make_rfi, client_for, actor):
    row = make_rfi()
    response = delete(client_for(getattr(world, actor)), row)
    assert response.status_code == (404 if actor in {"peer", "other"} else 403)
    assert Revision.objects.get(pk=row.id).deleted_at is None


def test_unassigned_owner_cannot_delete(world, make_rfi, client_for):
    row = make_rfi()
    Membership.objects.filter(user=world.contractor, package=world.package).delete()
    assert delete(client_for(world.contractor), row).status_code == 404
    assert Revision.objects.get(pk=row.id).deleted_at is None


@pytest.mark.parametrize("status", ["SUBMITTED", "SCHEDULED", "INSPECTED", "APPROVED", "REJECTED", "PARTLY_APPROVED"])
def test_non_draft_cannot_be_deleted(world, make_rfi, client_for, status):
    row = make_rfi(status="INSPECTED" if status in {"REJECTED", "PARTLY_APPROVED"} else status)
    if status == "REJECTED":
        row = reject_rfi(world.engineer, row.id, row.version, "Repair")
    if status == "PARTLY_APPROVED":
        row = approve_rfi(world.engineer, row.id, row.version, 100, 400, "Repair ends")
    assert delete(client_for(world.contractor), row).status_code == 400
    assert Revision.objects.get(pk=row.id).deleted_at is None


@pytest.mark.parametrize("partial", [False, True])
def test_correction_drafts_cannot_be_deleted(world, make_rfi, client_for, partial):
    row = make_rfi(status="INSPECTED")
    if partial:
        parent = approve_rfi(world.engineer, row.id, row.version, 100, 400, "Repair ends")
        child = parent.children.first()
    else:
        parent = reject_rfi(world.engineer, row.id, row.version, "Repair")
        child = resubmit_rfi(world.contractor, row.id, parent.version)
    assert delete(client_for(world.contractor), child).status_code == 400
    assert Revision.objects.get(pk=child.id).deleted_at is None


def test_stale_version_and_missing_version(world, make_rfi, client_for):
    row = make_rfi()
    client = client_for(world.contractor)
    assert delete(client, row, 99).status_code == 409
    assert client.delete(f"/api/v1/rfis/{row.id}/", {}, format="json").status_code == 400
    assert client.delete(f"/api/v1/rfis/{row.id}/", {"version": 1, "deleted_by": world.admin.id}, format="json").status_code == 400
    assert Revision.objects.get(pk=row.id).deleted_at is None


def test_previously_submitted_draft_cannot_be_deleted(world, make_rfi, client_for):
    row = make_rfi()
    Revision.objects.filter(pk=row.id).update(submitted_at=timezone.now())
    assert delete(client_for(world.contractor), row).status_code == 400
