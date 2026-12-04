from datetime import timedelta
from django.utils import timezone
from apps.packages.models import Layer
from apps.rfi.intervals import range_data, subtract_ranges
from apps.rfi.models import Reservation, Revision


def stuck_stretches(packages, instant=None):
    instant = instant or timezone.now()
    layers = list(Layer.objects.all())
    result = []
    for lower, upper in zip(layers, layers[1:]):
        approved = Reservation.objects.filter(package__in=packages, layer=lower,
            approval__approved_at__lt=instant - timedelta(days=30)).select_related(
                "approval", "package", "revision__rfi")
        for row in approved:
            started = Revision.objects.filter(rfi__package=row.package, rfi__layer=upper,
                submitted_at__lte=instant).values_list("start", "end")
            for start, end in subtract_ranges([(row.start, row.end)], started):
                result.append({"package": row.package_id, "package_code": row.package.code,
                               "layer": lower.id, "layer_code": lower.code, "next_layer": upper.code,
                               **range_data(start, end), "approved_at": row.approval.approved_at,
                               "duration_days": (instant - row.approval.approved_at).days,
                               "rfi_id": row.revision_id, "number": row.revision.number})
    return result


def overdue_inspections(query, instant=None):
    instant = instant or timezone.now()
    rows = query.filter(status__in=["SUBMITTED", "SCHEDULED"],
                        submitted_at__lt=instant - timedelta(hours=48))
    return [{"id": row.id, "number": row.number, "package": row.rfi.package_id,
             "layer": row.rfi.layer_id, **range_data(row.start, row.end), "status": row.status,
             "submitted_at": row.submitted_at,
             "duration_hours": round((instant - row.submitted_at).total_seconds() / 3600, 2)}
            for row in rows]
