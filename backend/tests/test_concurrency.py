from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import pytest
from django.db import DatabaseError, close_old_connections, connection, connections, transaction
from rest_framework.test import APIClient
from apps.rfi.models import ApprovedSegment, Reservation, Revision

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def run_race(actions):
    assert connection.vendor == "postgresql"
    barrier = Barrier(2)

    def run(action):
        close_old_connections()
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                pid = cursor.fetchone()[0]
            barrier.wait(timeout=10)
            return pid, action()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run, action) for action in actions]
        results = [future.result(timeout=30) for future in futures]
    assert results[0][0] != results[1][0]
    return [result for pid, result in results]


def post_action(user, path, data):
    def action():
        client = APIClient()
        client.force_authenticate(user=user)
        response = client.post(path, data, format="json")
        return response.status_code, response.data
    return action


def test_two_engineers_approve_once(world, make_rfi):
    row = make_rfi(status="INSPECTED")
    path = f"/api/v1/rfis/{row.id}/approve/"
    results = run_race([post_action(user, path, {"version": row.version})
                        for user in [world.engineer, world.engineer2]])
    assert sorted(status for status, data in results) == [200, 409]
    conflict = next(data for status, data in results if status == 409)
    assert "already been modified" in str(conflict)
    assert ApprovedSegment.objects.count() == 1
    assert Revision.objects.count() == 1


def test_two_overlapping_submissions(world, make_rfi):
    rows = [make_rfi(0, 500), make_rfi(200, 700)]
    results = run_race([post_action(world.contractor, f"/api/v1/rfis/{row.id}/submit/",
                                    {"version": row.version}) for row in rows])
    assert sorted(status for status, data in results) == [200, 409]
    assert Reservation.objects.count() == 1


def test_concurrent_number_allocation(world):
    data = {"package": world.package.id, "layer": world.layers[0].id, "start": 0, "end": 500}
    results = run_race([post_action(world.contractor, "/api/v1/rfis/", data) for index in range(2)])
    assert [status for status, data in results] == [201, 201]
    assert len({data["number"] for status, data in results}) == 2


def test_exclusion_constraint_blocks_concurrent_raw_inserts(world, make_rfi):
    rows = [make_rfi(0, 500), make_rfi(200, 700)]

    def insert(row):
        def action():
            try:
                with transaction.atomic():
                    Reservation.objects.create(package=world.package, layer=world.layers[0],
                                                revision=row, start=row.start, end=row.end)
                return "created"
            except DatabaseError as exc:
                assert exc.__cause__.sqlstate in {"23P01", "40P01"}
                return "conflict"
        return action

    assert sorted(run_race([insert(row) for row in rows])) == ["conflict", "created"]
