from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from apps.accounts.models import Company, User
from apps.packages.models import Layer, Membership, Package
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import create_rfi
from apps.rfi.services.workflow import inspect_rfi, schedule_rfi, submit_rfi

pytest_plugins = ["tests.panel_setup"]


@pytest.fixture(autouse=True)
def fast_hashing(settings):
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def world(db):
    company = Company.objects.create(name="Road Works")
    other_company = Company.objects.create(name="Other Works")
    users = {}
    for name, role, employer in [("contractor", "CONTRACTOR", company),
        ("peer", "CONTRACTOR", company), ("other", "CONTRACTOR", other_company),
        ("engineer", "ENGINEER", None), ("engineer2", "ENGINEER", None),
        ("manager", "MANAGER", None), ("admin", "ADMIN", None)]:
        users[name] = User.objects.create_user(username=name, role=role, company=employer,
                                                password="TestStrong!2026")
    package = Package.objects.create(code="PKG-1", name="Package 1")
    second = Package.objects.create(code="PKG-2", name="Package 2")
    for user in users.values():
        Membership.objects.create(package=package, user=user)
    layers = [Layer.objects.create(code=code, name=code, position=index)
              for index, code in enumerate(["EMB", "SG", "GSB", "WMM", "DBM", "BC"], 1)]
    return SimpleNamespace(package=package, second=second, layers=layers, **users)


@pytest.fixture
def client_for():
    def factory(user):
        client = APIClient()
        client.force_authenticate(user=user)
        return client
    return factory


@pytest.fixture
def make_rfi(world):
    def factory(start=0, end=500, layer=None, status="DRAFT", age_days=0):
        instant = timezone.now() - timedelta(days=age_days)
        with patch("django.utils.timezone.now", return_value=instant):
            row = create_rfi(world.contractor, world.package, layer or world.layers[0], start, end)
            if status == "DRAFT":
                return row
            row = submit_rfi(world.contractor, row.id, row.version)
            if status == "SUBMITTED":
                return row
            row = schedule_rfi(world.engineer, row.id, row.version, instant + timedelta(days=1))
            if status == "SCHEDULED":
                return row
            row = inspect_rfi(world.engineer, row.id, row.version, "Checked")
            if status == "INSPECTED":
                return row
            return approve_rfi(world.engineer, row.id, row.version)
    return factory
