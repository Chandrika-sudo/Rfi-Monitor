from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.common.access import require_role
from apps.packages.models import Package


@transaction.atomic
def archive_packages(user, kind):
    require_role(user, "ADMIN")
    if kind not in {"PANEL", "TEST"}:
        raise ValidationError("Only explicitly identified demonstration packages can be archived.")
    packages = Package.objects.select_for_update().filter(kind=kind, archived_at__isnull=True).order_by("id")
    for package in packages:
        before = snapshot(package)
        package.archived_at = timezone.now()
        package.archived_by = user
        package.save(update_fields=["archived_at", "archived_by"])
        record(user, "archive_demo_package", package, before, package)
