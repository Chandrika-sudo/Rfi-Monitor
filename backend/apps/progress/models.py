from django.db import models


class MonthlyPlan(models.Model):
    package = models.ForeignKey("packages.Package", on_delete=models.PROTECT)
    layer = models.ForeignKey("packages.Layer", on_delete=models.PROTECT)
    month = models.DateField()
    planned_metres = models.PositiveIntegerField()

    class Meta:
        ordering = ["month", "id"]
        constraints = [
            models.UniqueConstraint(fields=["package", "layer", "month"], name="unique_monthly_plan"),
            models.CheckConstraint(condition=models.Q(planned_metres__lte=20000), name="plan_within_package"),
            models.CheckConstraint(condition=models.Q(month__day=1), name="plan_month_first_day"),
        ]
