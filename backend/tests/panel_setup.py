from io import StringIO
from types import SimpleNamespace
import pytest
from django.core.management import call_command
from apps.accounts.models import User
from apps.packages.models import DemoState, Package


@pytest.fixture
def demo(db, monkeypatch):
    monkeypatch.setenv("DEMO_PASSWORD", "RoadDemo!2026")
    call_command("seed_demo", stdout=StringIO())
    call_command("reset_panel", stdout=StringIO())
    users = {user.username: user for user in User.objects.all()}
    return SimpleNamespace(package=DemoState.objects.get(name="panel").package,
                           ordinary=list(Package.objects.filter(kind="REGULAR")), **users)
