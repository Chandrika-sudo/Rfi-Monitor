from datetime import date
from django.core.files.uploadedfile import SimpleUploadedFile
import pytest
from rest_framework.exceptions import ValidationError
from apps.progress.models import MonthlyPlan
from apps.progress.plan_services import import_plans

pytestmark = pytest.mark.django_db
HEADER = "package_code,layer_code,month,planned_km\n"


def upload(content):
    return SimpleUploadedFile("plan.csv", content.encode(), content_type="text/csv")


def test_csv_import_valid_and_incremental(world, client_for):
    content = HEADER + "PKG-1,EMB,2026-01,0.3\nPKG-1,EMB,2026-02,1.7\n"
    response = client_for(world.manager).post("/api/v1/plans/import/", {"file": upload(content)})
    assert response.status_code == 201
    assert list(MonthlyPlan.objects.values_list("planned_metres", flat=True)) == [300, 1700]
    repeat = client_for(world.manager).post("/api/v1/plans/import/", {"file": upload(content)})
    assert repeat.status_code == 400 and MonthlyPlan.objects.count() == 2


@pytest.mark.parametrize("rows", [
    "BAD,EMB,2026-01,1", "PKG-1,BAD,2026-01,1", "PKG-1,EMB,2026-13,1",
    "PKG-1,EMB,2026-01,-1", "PKG-1,EMB,2026-01,NaN", "PKG-1,EMB,2026-01,Infinity",
    "PKG-1,EMB,2026-01,0.0001", "PKG-1,EMB,2026-01,21",
    "PKG-1,EMB,2026-01,1\nPKG-1,EMB,2026-01,1", "PKG-1,EMB,2026-01",
    "PKG-1,EMB,2026-01,1,extra", "PKG-1,EMB,2026-01,11\nPKG-1,EMB,2026-02,10",
])
def test_failed_csv_is_atomic(world, client_for, rows):
    response = client_for(world.manager).post("/api/v1/plans/import/", {"file": upload(HEADER + rows)})
    assert response.status_code == 400
    assert not MonthlyPlan.objects.exists()


def test_existing_total_and_package_access(world):
    row = {"package": world.package, "layer": world.layers[0], "month": date(2026, 1, 1),
           "planned_metres": 15000}
    import_plans(world.manager, [row])
    with pytest.raises(ValidationError):
        import_plans(world.manager, [dict(row, month=date(2026, 2, 1), planned_metres=6000)])
    assert MonthlyPlan.objects.count() == 1


@pytest.mark.parametrize("actor", ["contractor", "engineer", "admin"])
def test_only_manager_manages_plans(world, client_for, actor):
    response = client_for(getattr(world, actor)).post("/api/v1/plans/", {
        "package": world.package.id, "layer": world.layers[0].id, "month": "2026-01", "planned_km": "1"})
    assert response.status_code == 403


def test_plan_edit_delete_and_no_actual_input(world, client_for):
    client = client_for(world.manager)
    response = client.post("/api/v1/plans/", {"package": world.package.id,
        "layer": world.layers[0].id, "month": "2026-01", "planned_km": "1"})
    assert response.status_code == 201
    path = f"/api/v1/plans/{response.data['id']}/"
    assert client.patch(path, {"actual_km": 5}).status_code == 400
    assert client.patch(path, {"planned_km": "2"}).data["planned_metres"] == 2000
    assert client.delete(path).status_code == 204
