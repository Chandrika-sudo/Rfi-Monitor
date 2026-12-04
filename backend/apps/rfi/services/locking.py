from contextlib import contextmanager
from django.db import transaction
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from apps.common.access import require_package, require_role
from apps.common.errors import Conflict
from apps.packages.models import Package
from apps.rfi.models import Revision


@contextmanager
def locked_revision(user, revision_id, version, role):
    require_role(user, role)
    try:
        package_id = Revision.objects.values_list("rfi__package_id", flat=True).get(pk=revision_id)
    except Revision.DoesNotExist as exc:
        raise NotFound() from exc
    with transaction.atomic():
        package = Package.objects.select_for_update().get(pk=package_id)
        require_package(user, package)
        revision = Revision.objects.select_for_update(of=("self",)).select_related(
            "rfi__package", "rfi__layer", "rfi__owner").get(pk=revision_id)
        if role == "CONTRACTOR" and revision.rfi.owner_id != user.id:
            raise PermissionDenied("Only the creating contractor can change this RFI.")
        if revision.deleted_at is not None:
            raise Conflict("This RFI draft has already been deleted.")
        if revision.version != version:
            raise Conflict()
        yield revision


def require_status(revision, expected):
    if revision.status != expected:
        raise ValidationError({"status": f"Expected {expected}; this RFI is {revision.status}."})
