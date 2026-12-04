from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.rfi.intervals import subtract_ranges, union_length
from apps.rfi.models import ApprovedSegment
from apps.rfi.rules import validate_eligibility
from .drafts import new_revision
from .locking import locked_revision, require_status
from .workflow import save_status


def approve_rfi(user, revision_id, version, start=None, end=None, reason=""):
    with locked_revision(user, revision_id, version, "ENGINEER") as revision:
        require_status(revision, "INSPECTED")
        partial = start is not None or end is not None
        start = revision.start if start is None else start
        end = revision.end if end is None else end
        if start < revision.start or end > revision.end:
            raise ValidationError("Approved range must be contained in the inspected range.")
        validate_eligibility(revision, start, end)
        rejected = subtract_ranges([(revision.start, revision.end)], [(start, end)])
        if partial and (not rejected or not reason.strip()):
            raise ValidationError("Partial approval requires a proper subrange and a rejection reason.")
        partition = [(start, end)] + rejected
        if union_length(partition) != revision.end - revision.start or (
                sum(right - left for left, right in partition) != revision.end - revision.start):
            raise ValidationError("Approved and rejected portions must exactly partition the RFI.")
        reservation = revision.reservation
        before = snapshot(reservation)
        reservation.start, reservation.end = start, end
        reservation.save()
        record(user, "approve_range", reservation, before, revision.rfi.package)
        now = timezone.now()
        approval = ApprovedSegment.objects.create(reservation=reservation, engineer=user, approved_at=now)
        record(user, "approve_segment", approval, package=revision.rfi.package)
        for left, right in rejected:
            new_revision(user, revision, left, right)
        status = "PARTLY_APPROVED" if rejected else "APPROVED"
        return save_status(user, revision, status, "approve", decided_at=now, reason=reason)
