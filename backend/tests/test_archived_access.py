from io import StringIO
import pytest
from django.core.management import call_command
from django.db import IntegrityError, transaction
from rest_framework.exceptions import PermissionDenied
from apps.accounts.models import User
from apps.packages.models import Membership, Package
from apps.progress.models import MonthlyPlan
from apps.rfi.models import Inspection, Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.deletion import delete_draft
from apps.rfi.services.drafts import create_rfi, edit_draft
from apps.rfi.services.workflow import inspect_rfi, reject_rfi, schedule_rfi, submit_rfi

pytestmark = pytest.mark.django_db


def test_archived_workflow_and_admin_mutations_are_blocked(demo, client_for):
    package = demo.package
    draft = Revision.objects.get(rfi__package=package, status="DRAFT")
    inspected = Revision.objects.get(rfi__package=package, status="INSPECTED")
    plan = MonthlyPlan.objects.filter(package=package).first()
    member = Membership.objects.get(package=package, user=demo.contractor)
    call_command("reset_panel", stdout=StringIO())
    package.refresh_from_db()
    contractor = client_for(demo.contractor)
    assert contractor.post("/api/v1/rfis/", {"package": package.id, "layer": draft.rfi.layer_id,
                                           "start": 0, "end": 500}, format="json").status_code == 403
    assert contractor.post(f"/api/v1/rfis/{draft.id}/submit/", {"version": draft.version}).status_code == 404
    for action in ["schedule", "inspect", "approve", "reject", "partial-approve"]:
        assert client_for(demo.engineer1).post(f"/api/v1/rfis/{inspected.id}/{action}/", {"version": inspected.version}).status_code == 404
    assert client_for(demo.manager).patch(f"/api/v1/plans/{plan.id}/", {"planned_km": "1"}).status_code == 404
    admin = client_for(demo.admin)
    assert admin.patch(f"/api/v1/packages/{package.id}/", {"name": "Changed"}).status_code == 404
    assert admin.delete(f"/api/v1/memberships/{member.id}/").status_code == 404
    unassigned = User.objects.create_user(username="unassigned", role="ENGINEER")
    assert admin.post("/api/v1/memberships/", {"package": package.id, "user": unassigned.id}).status_code == 403
    for service in [submit_rfi, edit_draft, delete_draft]:
        with pytest.raises(PermissionDenied):
            service(demo.contractor, draft.id, draft.version)
    for service in [approve_rfi, inspect_rfi]:
        with pytest.raises(PermissionDenied):
            service(demo.engineer1, inspected.id, inspected.version)
    with pytest.raises(PermissionDenied):
        schedule_rfi(demo.engineer1, inspected.id, inspected.version, plan.month)
    with pytest.raises(PermissionDenied):
        reject_rfi(demo.engineer1, inspected.id, inspected.version, "Changed")
    with pytest.raises(PermissionDenied):
        create_rfi(demo.contractor, package, draft.rfi.layer, 0, 500)


@pytest.mark.parametrize("actor", ["contractor", "engineer1", "manager", "admin"])
def test_archive_read_access_is_admin_only(demo, client_for, actor):
    package = demo.package
    row = Revision.objects.get(rfi__package=package, status="APPROVED", rfi__layer__code="EMB", start=10000)
    call_command("reset_panel", stdout=StringIO())
    client = client_for(getattr(demo, actor))
    path = f"/api/v1/archives/{package.id}/"
    expected = 200 if actor == "admin" else 403
    assert client.get("/api/v1/archives/").status_code == expected
    assert client.get(path).status_code == expected
    assert client.get(path + "rfis/").status_code == expected
    result = client.get(path + f"rfis/{row.id}/")
    assert result.status_code == expected
    if actor == "admin":
        assert result.data["approved"] == {"start": row.start, "end": row.end}
        assert result.data["revision"]["inspection"]["inspected_at"]
        assert client.patch(path, {"name": "Changed"}).status_code == 405
        assert client.delete(path).status_code == 405
        assert client.get("/api/v1/audit/", {"package": package.id}).data["count"] > 0


def test_database_blocks_archived_mutation_and_restore(demo):
    package = demo.package
    call_command("reset_panel", stdout=StringIO())
    changes = [lambda: Package.objects.filter(pk=package.id).update(archived_at=None, archived_by=None),
        lambda: Package.objects.filter(pk=package.id).update(name="Changed"),
        lambda: Revision.objects.filter(rfi__package=package, status="DRAFT").update(notes="Changed"),
        lambda: MonthlyPlan.objects.filter(package=package).update(planned_metres=0),
        lambda: Inspection.objects.filter(revision__rfi__package=package).update(notes="Changed"),
        lambda: Membership.objects.filter(package=package).delete()]
    for change in changes:
        with pytest.raises(IntegrityError), transaction.atomic():
            change()
