from datetime import date, timedelta
from unittest.mock import patch
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.rfi.models import Revision
from apps.rfi.services.approval import approve_rfi
from apps.rfi.services.drafts import create_rfi
from apps.rfi.services.workflow import inspect_rfi, reject_rfi, schedule_rfi, submit_rfi
from apps.progress.plan_services import import_plans


def seed_rfi(accounts, package, layer, start, end, status="APPROVED", age=45):
    instant = timezone.now() - timedelta(days=age)
    with patch("django.utils.timezone.now", return_value=instant):
        contractor, engineer = accounts["contractor"], accounts["engineer1"]
        row = create_rfi(contractor, package, layer, start, end, "Demonstration")
        if status == "DRAFT":
            return row
        row = submit_rfi(contractor, row.id, row.version)
        if status == "SUBMITTED":
            return row
        row = schedule_rfi(engineer, row.id, row.version, instant + timedelta(days=1))
        if status == "SCHEDULED":
            return row
        row = inspect_rfi(engineer, row.id, row.version, "Field checks completed")
        if status == "INSPECTED":
            return row
        if status == "REJECTED":
            return reject_rfi(engineer, row.id, row.version, "Compaction requires correction")
        if status == "PARTLY_APPROVED":
            return approve_rfi(engineer, row.id, row.version, start + 100, end - 100, "Repair edges")
        return approve_rfi(engineer, row.id, row.version)


def seed_panel(accounts, package, layers):
    for layer in layers[:2]:
        seed_rfi(accounts, package, layer, 10000, 11000)
    seed_rfi(accounts, package, layers[2], 10000, 10500)
    seed_rfi(accounts, package, layers[2], 10700, 11000)
    seed_rfi(accounts, package, layers[3], 10000, 11000, "DRAFT", 0)
    seed_rfi(accounts, package, layers[3], 10000, 10500, "INSPECTED", 1)
    if package.kind in {"PANEL", "TEST"}:
        seed_minimum(accounts, package, layers[0])


def seed_minimum(accounts, package, layer):
    if Revision.objects.filter(rfi__package=package, rfi__layer=layer, start__lt=13100, end__gt=12000).exists():
        raise ValidationError("Variant D demonstration stretch is already in use.")
    for start, end in [(12000, 12200), (12250, 12450)]:
        seed_rfi(accounts, package, layer, start, end)


def seed_plans(accounts, packages, layers):
    rows = [{"package": package, "layer": layer, "month": date(timezone.localdate().year, month, 1),
             "planned_metres": 5000} for package in packages for layer in layers for month in range(1, 5)]
    import_plans(accounts["manager"], rows)
