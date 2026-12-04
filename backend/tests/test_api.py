import pytest
from rest_framework.test import APIClient
from apps.packages.models import Membership

pytestmark = pytest.mark.django_db


def test_jwt_login_refresh_me(world):
    client = APIClient()
    assert client.get("/api/v1/auth/me/").status_code == 401
    response = client.post("/api/v1/auth/login/", {"username": "contractor", "password": "TestStrong!2026"})
    assert response.status_code == 200
    client.credentials(HTTP_AUTHORIZATION="Bearer " + response.data["access"])
    me = client.get("/api/v1/auth/me/")
    assert me.data["role"] == "CONTRACTOR" and me.data["package_ids"] == [world.package.id]
    assert client.post("/api/v1/auth/refresh/", {"refresh": response.data["refresh"]}).status_code == 200
    world.contractor.set_password("NewStrong!2027")
    world.contractor.save()
    assert client.get("/api/v1/auth/me/").status_code == 401


@pytest.mark.parametrize("actor", ["peer", "other"])
def test_cross_contractor_hidden(world, make_rfi, client_for, actor):
    row = make_rfi()
    client = client_for(getattr(world, actor))
    assert client.get(f"/api/v1/rfis/{row.id}/").status_code == 404
    assert client.post(f"/api/v1/rfis/{row.id}/submit/", {"version": 1}).status_code == 404
    assert client.get("/api/v1/rfis/").data["count"] == 0


def test_package_scope_and_unassigned_create(world, make_rfi, client_for):
    row = make_rfi()
    Membership.objects.filter(user=world.engineer).delete()
    client = client_for(world.engineer)
    assert client.get(f"/api/v1/rfis/{row.id}/").status_code == 404
    assert client.get("/api/v1/packages/").data["count"] == 0
    response = client_for(world.contractor).post("/api/v1/rfis/", {
        "package": world.second.id, "layer": world.layers[0].id, "start": 0, "end": 500}, format="json")
    assert response.status_code == 403


def test_strict_status_and_version(world, make_rfi, client_for):
    row = make_rfi()
    client = client_for(world.contractor)
    assert client.patch(f"/api/v1/rfis/{row.id}/", {"version": 1, "status": "APPROVED"}).status_code == 400
    assert client.post(f"/api/v1/rfis/{row.id}/submit/", {}).status_code == 400
    assert client.post(f"/api/v1/rfis/{row.id}/submit/", {"version": 1}).status_code == 200
    stale = client.post(f"/api/v1/rfis/{row.id}/submit/", {"version": 1})
    assert stale.status_code == 409 and "modified" in str(stale.data)
    assert client.delete(f"/api/v1/rfis/{row.id}/", {"version": 2}, format="json").status_code == 400


@pytest.mark.parametrize("actor", ["engineer", "manager", "admin"])
def test_only_contractor_can_create(world, client_for, actor):
    response = client_for(getattr(world, actor)).post("/api/v1/rfis/", {
        "package": world.package.id, "layer": world.layers[0].id, "start": "0+000", "end": "0+500"})
    assert response.status_code == 403


@pytest.mark.parametrize("actor", ["contractor", "manager", "admin"])
def test_only_engineer_can_approve(world, make_rfi, client_for, actor):
    row = make_rfi(status="INSPECTED")
    assert client_for(getattr(world, actor)).post(f"/api/v1/rfis/{row.id}/approve/",
                                                {"version": row.version}).status_code == 403


@pytest.mark.parametrize("start,end", [(0, 0), (200, 100), (-1, 200), (0, 20001)])
def test_bad_ranges_return_400(world, client_for, start, end):
    response = client_for(world.contractor).post("/api/v1/rfis/", {
        "package": world.package.id, "layer": world.layers[0].id, "start": start, "end": end}, format="json")
    assert response.status_code == 400 and "error" in response.data


def test_filter_history_and_stretch(world, make_rfi, client_for):
    first = make_rfi(0, 500)
    make_rfi(500, 1000)
    client = client_for(world.contractor)
    query = client.get("/api/v1/rfis/", {"start": "0+000", "end": "0+500", "package": world.package.id})
    assert query.data["count"] == 1
    assert client.get(f"/api/v1/rfis/{first.id}/history/").data["count"] == 1
    assert client.get("/api/v1/rfis/", {"package": "bad"}).status_code == 400
