import pytest
from django.db import IntegrityError, connection, transaction
from apps.audit.models import AuditLog
from apps.packages.models import Layer, Package
from apps.rfi.models import ApprovedSegment, Reservation, Revision

pytestmark = pytest.mark.django_db


def test_audit_creation_and_immutability(world, make_rfi, client_for):
    row = make_rfi(status="APPROVED")
    logs = AuditLog.objects.filter(entity_type="rfi.Revision", entity_id=str(row.id))
    assert set(logs.values_list("action", flat=True)) >= {"create_draft", "submit", "schedule", "inspect", "approve"}
    log = logs.first()
    for sql in ["UPDATE audit_auditlog SET action = 'tampered' WHERE id = %s",
                "DELETE FROM audit_auditlog WHERE id = %s"]:
        with pytest.raises(IntegrityError), transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(sql, [log.id])
    assert client_for(world.engineer).get("/api/v1/audit/").status_code == 403
    admin = client_for(world.admin)
    assert admin.get("/api/v1/audit/").status_code == 200
    assert admin.patch(f"/api/v1/audit/{log.id}/", {"action": "change"}).status_code == 405
    assert admin.delete(f"/api/v1/audit/{log.id}/").status_code == 405


def test_approved_records_immutable_in_database(world, make_rfi):
    row = make_rfi(status="APPROVED")
    changes = [lambda: Revision.objects.filter(pk=row.id).update(notes="Tamper"),
               lambda: ApprovedSegment.objects.filter(reservation__revision=row).delete(),
               lambda: Reservation.objects.filter(revision=row).update(end=600)]
    for change in changes:
        with pytest.raises(IntegrityError), transaction.atomic():
            change()


def test_configuration_protected(world, make_rfi, client_for):
    make_rfi()
    client = client_for(world.admin)
    assert client.patch(f"/api/v1/layers/{world.layers[0].id}/", {"position": 10}).status_code == 400
    assert client.post("/api/v1/layers/", {"code": "NEW", "name": "New", "position": 10}).status_code == 400
    with pytest.raises(IntegrityError), transaction.atomic():
        Layer.objects.filter(pk=world.layers[0].id).update(position=10)
    with pytest.raises(IntegrityError), transaction.atomic():
        Package.objects.filter(pk=world.package.id).update(end=21000)


def test_admin_user_audit_has_no_password(world, client_for):
    response = client_for(world.admin).post("/api/v1/users/", {
        "username": "new-engineer", "role": "ENGINEER", "password": "StrongRoad!2026"})
    assert response.status_code == 201
    log = AuditLog.objects.get(entity_type="accounts.User", entity_id=str(response.data["id"]))
    assert "password" not in log.current and "password" not in response.data
    assert client_for(world.contractor).get("/api/v1/users/").status_code == 403


def test_database_exclusion_even_without_service(world, make_rfi):
    first = make_rfi(status="SUBMITTED")
    duplicate = make_rfi(200, 700)
    with pytest.raises(IntegrityError), transaction.atomic():
        Reservation.objects.create(package=world.package, layer=world.layers[0],
                                    revision=duplicate, start=200, end=700)
    assert Reservation.objects.count() == 1
