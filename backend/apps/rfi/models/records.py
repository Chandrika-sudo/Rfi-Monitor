from django.conf import settings
from django.db import models


class RFI(models.Model):
    package = models.ForeignKey("packages.Package", on_delete=models.PROTECT)
    layer = models.ForeignKey("packages.Layer", on_delete=models.PROTECT)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    company = models.ForeignKey("accounts.Company", on_delete=models.PROTECT)
    number = models.CharField(max_length=80, unique=True)
    next_revision = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)


class Revision(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        SCHEDULED = "SCHEDULED", "Scheduled"
        INSPECTED = "INSPECTED", "Inspected"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        PARTLY_APPROVED = "PARTLY_APPROVED", "Partly Approved"

    rfi = models.ForeignKey(RFI, on_delete=models.PROTECT, related_name="revisions")
    parent = models.ForeignKey("self", null=True, on_delete=models.PROTECT, related_name="children")
    revision = models.PositiveIntegerField(default=0)
    start = models.PositiveIntegerField()
    end = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    version = models.PositiveIntegerField(default=1)
    notes = models.TextField(blank=True, max_length=5000)
    reason = models.TextField(blank=True, max_length=2000)
    submitted_at = models.DateTimeField(null=True)
    decided_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, editable=False, db_index=True)
    deleted_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, editable=False,
                                   on_delete=models.PROTECT, related_name="deleted_rfi_drafts")

    @property
    def number(self):
        return self.rfi.number if self.revision == 0 else f"{self.rfi.number}/R{self.revision}"

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(fields=["rfi", "revision"], name="unique_rfi_revision"),
            models.CheckConstraint(condition=models.Q(start__lt=models.F("end"), end__lte=20000),
                                   name="valid_revision_range"),
            models.CheckConstraint(condition=models.Q(status__in=[
                "DRAFT", "SUBMITTED", "SCHEDULED", "INSPECTED", "APPROVED", "REJECTED",
                "PARTLY_APPROVED"]), name="valid_rfi_status"),
            models.CheckConstraint(condition=(~models.Q(status__in=["REJECTED", "PARTLY_APPROVED"])
                                   | ~models.Q(reason="")), name="rejection_reason_required"),
            models.CheckConstraint(condition=(models.Q(deleted_at__isnull=True, deleted_by__isnull=True)
                | models.Q(deleted_at__isnull=False, deleted_by__isnull=False, status="DRAFT",
                           revision=0, parent__isnull=True, submitted_at__isnull=True)), name="valid_draft_deletion"),
        ]
        indexes = [models.Index(fields=["status", "submitted_at"]),
                   models.Index(fields=["rfi", "start", "end"])]


class Inspection(models.Model):
    revision = models.OneToOneField(Revision, on_delete=models.PROTECT, related_name="inspection")
    engineer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    scheduled_at = models.DateTimeField()
    inspected_at = models.DateTimeField(null=True)
    notes = models.TextField(blank=True, max_length=5000)
