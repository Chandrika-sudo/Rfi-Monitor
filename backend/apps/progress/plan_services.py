from collections import defaultdict
from django.db import transaction
from django.db.models import Sum
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.common.access import require_package, require_role
from apps.packages.models import Package
from .models import MonthlyPlan

def lock_packages(user, rows):
    ids = sorted({row["package"].id for row in rows})
    packages = Package.objects.select_for_update().filter(id__in=ids).order_by("id")
    for package in packages:
        require_package(user, package)


@transaction.atomic
def import_plans(user, rows):
    require_role(user, "MANAGER")
    lock_packages(user, rows)
    totals = defaultdict(int)
    keys = set()
    for row in rows:
        package, layer, month = row["package"], row["layer"], row["month"]
        key = (package.id, layer.id, month)
        if key in keys or MonthlyPlan.objects.filter(package=package, layer=layer, month=month).exists():
            raise ValidationError("Duplicate package-layer-month entry; edit an existing plan separately.")
        keys.add(key)
        totals[(package.id, layer.id)] += row["planned_metres"]
    for (package_id, layer_id), total in totals.items():
        current = MonthlyPlan.objects.filter(package_id=package_id, layer_id=layer_id).aggregate(
            total=Sum("planned_metres"))["total"] or 0
        if current + total > 20000:
            raise ValidationError("Total incremental plan exceeds package length for a layer.")
    plans = []
    for row in rows:
        plan = MonthlyPlan.objects.create(**row)
        record(user, "create_plan", plan, package=plan.package)
        plans.append(plan)
    return plans


@transaction.atomic
def update_plan(user, plan_id, data):
    require_role(user, "MANAGER")
    package = Package.objects.select_for_update().get(monthlyplan__id=plan_id)
    require_package(user, package)
    plan = MonthlyPlan.objects.select_for_update().get(pk=plan_id)
    before = snapshot(plan)
    total = MonthlyPlan.objects.filter(package=package, layer=plan.layer).exclude(pk=plan.pk).aggregate(
        total=Sum("planned_metres"))["total"] or 0
    if total + data.get("planned_metres", plan.planned_metres) > package.end - package.start:
        raise ValidationError("Total incremental plan exceeds package length for a layer.")
    for name, value in data.items():
        setattr(plan, name, value)
    plan.full_clean()
    plan.save()
    record(user, "update_plan", plan, before, package)
    return plan


@transaction.atomic
def delete_plan(user, plan_id):
    require_role(user, "MANAGER")
    package = Package.objects.select_for_update().get(monthlyplan__id=plan_id)
    require_package(user, package)
    plan = MonthlyPlan.objects.select_for_update().get(pk=plan_id)
    record(user, "delete_plan", plan, snapshot(plan), package)
    plan.delete()
