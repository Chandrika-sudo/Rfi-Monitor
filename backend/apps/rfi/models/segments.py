from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import IntegerRangeField, RangeOperators
from django.db import models


class Reservation(models.Model):
    package = models.ForeignKey("packages.Package", on_delete=models.PROTECT)
    layer = models.ForeignKey("packages.Layer", on_delete=models.PROTECT)
    revision = models.OneToOneField("rfi.Revision", on_delete=models.PROTECT,
                                   related_name="reservation")
    start = models.PositiveIntegerField()
    end = models.PositiveIntegerField()
    span = models.GeneratedField(expression=models.Func(
        models.F("start"), models.F("end"), models.Value("[)"), function="int4range"),
        output_field=IntegerRangeField(), db_persist=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(start__lt=models.F("end"), end__lte=20000),
                                   name="valid_reservation_range"),
            ExclusionConstraint(name="no_reserved_overlap", expressions=[
                ("package", RangeOperators.EQUAL), ("layer", RangeOperators.EQUAL),
                ("span", RangeOperators.OVERLAPS)]),
        ]


class ApprovedSegment(models.Model):
    reservation = models.OneToOneField(Reservation, on_delete=models.PROTECT, related_name="approval")
    engineer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    approved_at = models.DateTimeField(db_index=True)
