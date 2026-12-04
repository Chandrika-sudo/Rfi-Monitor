from io import StringIO
import pytest
from django.core.management import call_command, CommandError
from apps.common.access import visible_packages
from apps.packages.models import Package

pytestmark = pytest.mark.django_db


def test_test_fixtures_require_isolated_workspace(demo):
    before = list(Package.objects.values())
    with pytest.raises(CommandError):
        call_command("prepare_e2e", stdout=StringIO())
    assert list(Package.objects.values()) == before


def test_repeated_test_setup_archives_its_own_fixtures_only(demo, settings):
    settings.E2E_WORKSPACE = True
    original = list(Package.objects.values())
    for _ in range(2):
        call_command("prepare_e2e", stdout=StringIO())
        assert Package.objects.filter(kind="TEST", archived_at__isnull=True).count() == 2
    assert list(Package.objects.exclude(kind="TEST").values()) == original
    settings.E2E_WORKSPACE = False
    assert not visible_packages(demo.admin).filter(kind="TEST").exists()
    assert not visible_packages(demo.contractor).filter(kind="TEST").exists()
