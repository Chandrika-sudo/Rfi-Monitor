from django.conf import settings
from django.db import models


class Package(models.Model):
    class Kind(models.TextChoices):
        REGULAR = "REGULAR", "Regular"
        PANEL = "PANEL", "Panel demonstration"
        TEST = "TEST", "Automated test fixture"

    code = models.SlugField(max_length=32, unique=True)
    name = models.CharField(max_length=150)
    start = models.PositiveIntegerField(default=0)
    end = models.PositiveIntegerField(default=20000)
    next_rfi = models.PositiveIntegerField(default=1, editable=False)
    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.REGULAR, editable=False)
    archived_at = models.DateTimeField(null=True, editable=False, db_index=True)
    archived_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, editable=False,
                                    on_delete=models.PROTECT, related_name="archived_demo_packages")

    class Meta:
        ordering = ["code"]
        constraints = [
            models.CheckConstraint(condition=models.Q(start=0, end=20000), name="package_twenty_km"),
            models.CheckConstraint(condition=models.Q(kind__in=["REGULAR", "PANEL", "TEST"]), name="valid_package_kind"),
            models.CheckConstraint(condition=(models.Q(archived_at__isnull=True, archived_by__isnull=True)
                | models.Q(kind__in=["PANEL", "TEST"], archived_at__isnull=False, archived_by__isnull=False)), name="valid_package_archive"),
            models.UniqueConstraint(fields=["kind"], condition=models.Q(kind="PANEL", archived_at__isnull=True),
                                    name="one_active_panel_package"),
        ]


class Membership(models.Model):
    package = models.ForeignKey(Package, on_delete=models.PROTECT, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                             related_name="memberships")

    class Meta:
        constraints = [models.UniqueConstraint(fields=["package", "user"], name="unique_membership")]


class Layer(models.Model):
    code = models.SlugField(max_length=16, unique=True)
    name = models.CharField(max_length=100)
    position = models.PositiveSmallIntegerField(unique=True)

    class Meta:
        ordering = ["position"]
        constraints = [models.CheckConstraint(condition=models.Q(position__gt=0),
                                              name="positive_layer_position")]


class DemoState(models.Model):
    name = models.CharField(max_length=32, primary_key=True)
    package = models.ForeignKey(Package, on_delete=models.PROTECT)
    created_at = models.DateTimeField(auto_now_add=True)
