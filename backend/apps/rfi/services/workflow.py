from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.common.errors import Conflict
from apps.rfi.models import Inspection, Reservation
from apps.rfi.rules import validate_eligibility
from .drafts import new_revision
from .locking import locked_revision, require_status


def save_status(user, revision, status, action, **values):
    before = snapshot(revision)
    revision.status = status
    revision.version += 1
    for name, value in values.items():
        setattr(revision, name, value)
    revision.save()
    record(user, action, revision, before, revision.rfi.package)
    return revision


def submit_rfi(user, revision_id, version):
    with locked_revision(user, revision_id, version, "CONTRACTOR") as revision:
        require_status(revision, "DRAFT")
        validate_eligibility(revision, submission=True)
        overlap = Reservation.objects.filter(package=revision.rfi.package, layer=revision.rfi.layer,
                                               start__lt=revision.end, end__gt=revision.start)
        if overlap.exists():
            raise Conflict("An active or approved RFI already reserves part of this range.")
        reservation = Reservation.objects.create(package=revision.rfi.package, layer=revision.rfi.layer,
                                                  revision=revision, start=revision.start, end=revision.end)
        record(user, "reserve", reservation, package=revision.rfi.package)
        return save_status(user, revision, "SUBMITTED", "submit", submitted_at=timezone.now())


def schedule_rfi(user, revision_id, version, scheduled_at):
    with locked_revision(user, revision_id, version, "ENGINEER") as revision:
        require_status(revision, "SUBMITTED")
        if scheduled_at < timezone.now():
            raise ValidationError({"scheduled_at": "Schedule must be in the future."})
        inspection = Inspection.objects.create(revision=revision, engineer=user, scheduled_at=scheduled_at)
        record(user, "schedule_inspection", inspection, package=revision.rfi.package)
        return save_status(user, revision, "SCHEDULED", "schedule")


def inspect_rfi(user, revision_id, version, notes=""):
    with locked_revision(user, revision_id, version, "ENGINEER") as revision:
        require_status(revision, "SCHEDULED")
        inspection = Inspection.objects.select_for_update().get(revision=revision)
        before = snapshot(inspection)
        inspection.inspected_at = timezone.now()
        inspection.engineer = user
        inspection.notes = notes
        inspection.save()
        record(user, "inspect", inspection, before, revision.rfi.package)
        return save_status(user, revision, "INSPECTED", "inspect")


def reject_rfi(user, revision_id, version, reason):
    with locked_revision(user, revision_id, version, "ENGINEER") as revision:
        require_status(revision, "INSPECTED")
        if not reason.strip():
            raise ValidationError({"reason": "Rejection requires a reason."})
        reservation = revision.reservation
        record(user, "release_rejected_range", reservation, snapshot(reservation), revision.rfi.package)
        reservation.delete()
        return save_status(user, revision, "REJECTED", "reject", reason=reason, decided_at=timezone.now())


def resubmit_rfi(user, revision_id, version):
    with locked_revision(user, revision_id, version, "CONTRACTOR") as revision:
        require_status(revision, "REJECTED")
        if revision.children.exists():
            raise Conflict("A correction revision already exists; submit that draft.")
        child = new_revision(user, revision, revision.start, revision.end)
        save_status(user, revision, "REJECTED", "create_correction")
        return child
