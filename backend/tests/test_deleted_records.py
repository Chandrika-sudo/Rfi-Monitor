from unittest.mock import patch
import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone
from apps.audit.models import AuditLog
from apps.rfi.models import Inspection, Reservation, Revision
from apps.rfi.services.deletion import delete_draft
from apps.rfi.services.drafts import edit_draft
from apps.rfi.services.workflow import submit_rfi
from apps.common.errors import Conflict

pytestmark = pytest.mark.django_db


def test_repeated_deletion_and_writes_are_blocked(world, make_rfi, client_for):
    row = make_rfi()
    delete_draft(world.contractor, row.id, row.version)
    client = client_for(world.contractor)
    path = f"/api/v1/rfis/{row.id}/"
    for version in (row.version, row.version + 1):
        assert client.delete(path, {"version": version}, format="json").status_code == 409
        assert client.patch(path, {"version": version, "notes": "Changed"}, format="json").status_code == 409
        assert client.post(path + "submit/", {"version": version}, format="json").status_code == 409
    assert client.patch(path, {"version": 2, "deleted_at": None}, format="json").status_code == 400
    assert AuditLog.objects.filter(action="delete_draft").count() == 1
    for action in (delete_draft, submit_rfi, edit_draft):
        with pytest.raises(Conflict):
            action(world.contractor, row.id, 2)


@pytest.mark.parametrize("actor", ["contractor", "engineer", "manager", "admin"])
def test_hidden_from_operational_queries_without_changing_reads_or_progress(world, make_rfi, client_for, actor):
    approved = make_rfi(0, 500, status="APPROVED")
    draft = make_rfi(1000, 1500)
    client = client_for(getattr(world, actor))
    progress = client.get("/api/v1/progress/layers/", {"package": world.package.id}).data
    delete_draft(world.contractor, draft.id, draft.version)
    assert client.get("/api/v1/rfis/").data["count"] == 1
    assert client.get("/api/v1/rfis/", {"status": "DRAFT"}).data["count"] == 0
    assert client.get("/api/v1/rfis/", {"start": "1+000", "end": "1+500"}).data["count"] == 0
    assert client.get(f"/api/v1/rfis/{draft.id}/").status_code == 404
    assert client.get(f"/api/v1/rfis/{draft.id}/history/").status_code == 404
    assert client.get(f"/api/v1/rfis/{approved.id}/").status_code == 200
    assert client.get("/api/v1/progress/layers/", {"package": world.package.id}).data == progress
    assert client.get("/api/v1/progress/strip/").data["count"] == 1
    assert Revision.objects.filter(pk=draft.id, deleted_at__isnull=False).exists()


def test_database_blocks_restore_workflow_and_new_revisions(world, make_rfi):
    row = delete_draft(world.contractor, make_rfi().id, 1)
    changes = [
        lambda: Revision.objects.filter(pk=row.id).update(deleted_at=None, deleted_by=None),
        lambda: Revision.objects.filter(pk=row.id).update(notes="Changed"),
        lambda: Revision.objects.create(rfi=row.rfi, parent=row, revision=1, start=0, end=500),
        lambda: Reservation.objects.create(package=world.package, layer=world.layers[0], revision=row, start=0, end=500),
        lambda: Inspection.objects.create(revision=row, engineer=world.engineer, scheduled_at=timezone.now()),
    ]
    for change in changes:
        with pytest.raises(IntegrityError), transaction.atomic():
            change()


def test_audit_failure_rolls_back_soft_deletion(world, make_rfi):
    row = make_rfi()
    count = AuditLog.objects.count()
    with patch("apps.rfi.services.deletion.record", side_effect=RuntimeError("Audit unavailable")):
        with pytest.raises(RuntimeError):
            delete_draft(world.contractor, row.id, row.version)
    row.refresh_from_db()
    assert row.deleted_at is None and row.deleted_by is None and row.version == 1
    assert AuditLog.objects.count() == count


def test_swagger_documents_required_delete_version(world, client_for):
    schema = client_for(world.contractor).get("/api/schema/", HTTP_ACCEPT="application/json").data
    operation = schema["paths"]["/api/v1/rfis/{id}/"]["delete"]
    body = operation["requestBody"]["content"]["application/json"]["schema"]
    assert body["required"] == ["version"] and body["properties"]["version"]["minimum"] == 1
