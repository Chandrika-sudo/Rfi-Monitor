import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from apps.packages.models import Membership
from apps.progress.models import MonthlyPlan
from apps.rfi.services.workflow import reject_rfi

pytestmark = pytest.mark.django_db
roles = ["contractor", "engineer", "manager", "admin"]


@pytest.mark.parametrize("actor", roles)
@pytest.mark.parametrize("action", ["edit", "resubmit"])
def test_own_draft_edit_and_correction_roles(world, make_rfi, client_for, actor, action):
    row = make_rfi(status="INSPECTED" if action == "resubmit" else "DRAFT")
    if action == "resubmit":
        row = reject_rfi(world.engineer, row.id, row.version, "Correction required")
    client = client_for(getattr(world, actor))
    path = f"/api/v1/rfis/{row.id}/"
    response = client.post(path + "resubmit/", {"version": row.version}, format="json") if action == "resubmit" else (
        client.patch(path, {"version": row.version, "notes": "Corrected"}, format="json"))
    assert response.status_code == ((201 if action == "resubmit" else 200) if actor == "contractor" else 403)


@pytest.mark.parametrize("actor", roles)
@pytest.mark.parametrize("kind", ["users", "companies", "packages", "layers", "memberships"])
@pytest.mark.parametrize("change", [False, True])
def test_admin_management_roles(world, client_for, actor, kind, change):
    member = Membership.objects.get(package=world.package, user=world.other)
    instances = {"users": world.engineer, "companies": world.contractor.company, "packages": world.second,
                 "layers": world.layers[0], "memberships": member}
    creates = {"users": {"username": "additional", "role": "ENGINEER", "password": "StrongRoad!2026"},
               "companies": {"name": "New Company"}, "packages": {"code": "PKG-NEW", "name": "New"},
               "layers": {"code": "NEW", "name": "New", "position": 7},
               "memberships": {"package": world.second.id, "user": world.engineer.id}}
    updates = {"users": {"email": "updated@example.com"}, "companies": {"name": "Updated Company"},
               "packages": {"name": "Updated"}, "layers": {"name": "Updated"}, "memberships": {}}
    path = f"/api/v1/{kind}/" + (f"{instances[kind].pk}/" if change else "")
    method = "delete" if change and kind == "memberships" else "patch" if change else "post"
    response = getattr(client_for(getattr(world, actor)), method)(path, updates[kind] if change else creates[kind], format="json")
    assert response.status_code == ((204 if method == "delete" else 200 if change else 201) if actor == "admin" else 403)


@pytest.mark.parametrize("actor", roles)
@pytest.mark.parametrize("action", ["create", "update", "delete", "import"])
def test_monthly_plan_management_roles(world, client_for, actor, action):
    plan = MonthlyPlan.objects.create(package=world.package, layer=world.layers[0], month="2026-01-01", planned_metres=1000)
    client = client_for(getattr(world, actor))
    path = f"/api/v1/plans/{plan.id}/"
    if action == "create":
        response = client.post("/api/v1/plans/", {"package": world.package.id, "layer": world.layers[0].id,
                                                "month": "2026-02", "planned_km": "1"}, format="json")
    elif action == "update":
        response = client.patch(path, {"planned_km": "2"}, format="json")
    elif action == "delete":
        response = client.delete(path)
    else:
        content = b"package_code,layer_code,month,planned_km\nPKG-1,EMB,2026-03,1\n"
        response = client.post("/api/v1/plans/import/", {"file": SimpleUploadedFile("plan.csv", content)})
    assert response.status_code == ((204 if action == "delete" else 200 if action == "update" else 201) if actor == "manager" else 403)
