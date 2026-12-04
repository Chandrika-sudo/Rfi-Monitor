from io import StringIO
import pytest
from django.core.management import call_command
from apps.packages.models import DemoState, Package
from apps.rfi.models import Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.workflow import submit_rfi
from apps.common.errors import CoverageError
from tests.test_concurrency import post_action
from tests.test_concurrency import run_race

pytestmark = [pytest.mark.django_db(transaction=True), pytest.mark.concurrency]


def test_simultaneous_resets_leave_one_active_panel(demo):
    def reset():
        call_command("reset_panel", stdout=StringIO())
        return True

    assert run_race([reset, reset]) == [True, True]
    active = Package.objects.get(kind="PANEL", archived_at__isnull=True)
    assert DemoState.objects.get(name="panel").package_id == active.id
    assert Package.objects.filter(kind="PANEL", archived_at__isnull=False).count() == 2
    assert Package.objects.filter(kind="REGULAR", archived_at__isnull=False).count() == 0


def test_reset_retains_all_three_panel_scenarios(demo, client_for):
    draft = Revision.objects.get(rfi__package=demo.package, status="DRAFT")
    with pytest.raises(CoverageError) as error:
        submit_rfi(demo.contractor, draft.id, draft.version)
    assert error.value.detail["message"] == "GSB not approved on 10+500 to 10+700."
    inspected = Revision.objects.get(rfi__package=demo.package, status="INSPECTED")
    partial = approve_rfi(demo.engineer1, inspected.id, inspected.version, 10000, 10300, "Repair remaining portion")
    assert partial.children.get().start == 10300
    progress = client_for(demo.manager).get("/api/v1/progress/layers/", {"package": demo.package.id}).data["results"]
    assert next(row for row in progress if row["layer_code"] == "WMM")["actual_km"] == 0.3
    call_command("reset_panel", stdout=StringIO())
    current = DemoState.objects.get(name="panel").package
    inspected = Revision.objects.get(rfi__package=current, status="INSPECTED")
    results = run_race([post_action(user, f"/api/v1/rfis/{inspected.id}/approve/", {"version": inspected.version})
                        for user in [demo.engineer1, demo.engineer2]])
    assert sorted(status for status, data in results) == [200, 409]
