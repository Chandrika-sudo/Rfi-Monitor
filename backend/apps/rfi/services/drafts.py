from django.db import transaction
from rest_framework.exceptions import ValidationError
from apps.accounts.models import User
from apps.audit.services import record, snapshot
from apps.common.access import require_package, require_role
from apps.packages.models import Package
from apps.rfi.models import RFI, Revision
from apps.rfi.rules import validate_bounds
from .locking import locked_revision, require_status


@transaction.atomic
def create_rfi(user, package, layer, start, end, notes=""):
    require_role(user, "CONTRACTOR")
    package = Package.objects.select_for_update().get(pk=package.pk)
    user = User.objects.select_for_update().get(pk=user.pk)
    require_role(user, "CONTRACTOR")
    require_package(user, package)
    validate_bounds(package, start, end)
    number = f"{package.code}/{layer.code}/{package.next_rfi:04d}"
    before = snapshot(package)
    package.next_rfi += 1
    package.save(update_fields=["next_rfi"])
    record(user, "allocate_number", package, before, package)
    rfi = RFI.objects.create(package=package, layer=layer, owner=user, company=user.company, number=number)
    revision = Revision.objects.create(rfi=rfi, start=start, end=end, notes=notes)
    record(user, "create_rfi", rfi, package=package)
    record(user, "create_draft", revision, package=package)
    return revision


def edit_draft(user, revision_id, version, **data):
    with locked_revision(user, revision_id, version, "CONTRACTOR") as revision:
        require_status(revision, "DRAFT")
        before = snapshot(revision)
        for name in ("start", "end", "notes"):
            if name in data:
                setattr(revision, name, data[name])
        validate_bounds(revision.rfi.package, revision.start, revision.end)
        if revision.parent_id and (revision.start != before["start"] or revision.end != before["end"]):
            raise ValidationError("Correction revisions retain their rejected range; edit notes instead.")
        revision.version += 1
        revision.save()
        record(user, "edit_draft", revision, before, revision.rfi.package)
        return revision


def new_revision(user, parent, start, end):
    rfi = RFI.objects.select_for_update().get(pk=parent.rfi_id)
    revision = Revision.objects.create(rfi=rfi, parent=parent, revision=rfi.next_revision,
                                       start=start, end=end, notes=parent.notes)
    before = snapshot(rfi)
    rfi.next_revision += 1
    rfi.save(update_fields=["next_revision"])
    record(user, "allocate_revision", rfi, before, rfi.package)
    record(user, "create_revision", revision, package=rfi.package)
    return revision
