from datetime import timedelta
import pytest
from django.utils import timezone

pytestmark = pytest.mark.django_db
roles = ["contractor", "engineer", "manager", "admin"]
actions = [("submit", "DRAFT", "contractor"), ("schedule", "SUBMITTED", "engineer"),
           ("inspect", "SCHEDULED", "engineer"), ("approve", "INSPECTED", "engineer"),
           ("reject", "INSPECTED", "engineer"), ("partial-approve", "INSPECTED", "engineer")]


@pytest.mark.parametrize("actor", roles)
@pytest.mark.parametrize("action,state,allowed", actions)
def test_workflow_role_matrix(world, make_rfi, client_for, actor, action, state, allowed):
    row = make_rfi(status=state)
    data = {"version": row.version}
    if action == "schedule":
        data["scheduled_at"] = (timezone.now() + timedelta(days=1)).isoformat()
    if action in ["reject", "partial-approve"]:
        data["reason"] = "Needs correction"
    if action == "partial-approve":
        data.update(start=100, end=400)
    response = client_for(getattr(world, actor)).post(f"/api/v1/rfis/{row.id}/{action}/", data, format="json")
    assert response.status_code == (200 if actor == allowed else 403)


def test_admin_assignment_changes_and_package_scope(world, client_for):
    admin = client_for(world.admin)
    created = admin.post("/api/v1/memberships/", {"package": world.second.id, "user": world.engineer.id})
    assert created.status_code == 201
    assert client_for(world.engineer).get("/api/v1/packages/").data["count"] == 2
    assert admin.delete(f"/api/v1/memberships/{created.data['id']}/").status_code == 204
    assert client_for(world.engineer).get("/api/v1/packages/").data["count"] == 1
    assert client_for(world.manager).post("/api/v1/packages/", {"code": "PKG-4", "name": "Four"}).status_code == 403


def test_manager_cannot_import_unassigned_package(world, client_for):
    response = client_for(world.manager).post("/api/v1/plans/", {
        "package": world.second.id, "layer": world.layers[0].id, "month": "2026-01", "planned_km": "1"})
    assert response.status_code == 403


def test_strip_hides_other_contractors_rfi_details(world, make_rfi, client_for):
    row = make_rfi(status="APPROVED")
    response = client_for(world.other).get("/api/v1/progress/strip/")
    assert response.data["results"][0]["start"] == row.start
    assert response.data["results"][0]["rfi_id"] is None
    assert client_for(world.other).get("/api/v1/progress/stuck-stretches/").data["count"] == 0
