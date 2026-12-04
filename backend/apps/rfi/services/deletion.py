from django.utils import timezone
from rest_framework.exceptions import ValidationError
from apps.audit.services import record, snapshot
from apps.rfi.models import Inspection, Reservation
from .locking import locked_revision, require_status


def delete_draft(user, revision_id, version):
    with locked_revision(user, revision_id, version, "CONTRACTOR") as revision:
        require_status(revision, "DRAFT")
        if revision.revision != 0 or revision.parent_id is not None or revision.submitted_at is not None:
            raise ValidationError("Only an original draft that has never been submitted can be deleted.")
        if revision.rfi.revisions.exclude(pk=revision.pk).exists() or Inspection.objects.filter(revision=revision).exists() or (
                Reservation.objects.filter(revision=revision).exists()):
            raise ValidationError("Drafts with inspection, reservation or correction history cannot be deleted.")
        before = snapshot(revision)
        revision.deleted_at = timezone.now()
        revision.deleted_by = user
        revision.version += 1
        revision.save()
        record(user, "delete_draft", revision, before, revision.rfi.package)
        return revision
