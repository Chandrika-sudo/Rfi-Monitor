from datetime import timedelta
from django.utils import timezone
from apps.rfi.intervals import union_length
from apps.rfi.models import Reservation
from .dates import cutoff, month_start, next_month
from .delay import delay_days, planned_at
from .models import MonthlyPlan


def get_timeline(package, layer, report_date):
    plans = list(MonthlyPlan.objects.filter(package=package, layer=layer))
    reservations = list(Reservation.objects.filter(package=package, layer=layer,
                        approval__isnull=False).select_related("approval"))
    months = [plan.month for plan in plans] + [month_start(timezone.localdate(row.approval.approved_at))
                                             for row in reservations]
    if not months:
        return []
    month = min(months)
    last = max(max(months), month_start(report_date))
    result = []
    while month <= last:
        end = next_month(month)
        day = min(report_date, end - timedelta(days=1))
        actual = union_length((row.start, row.end) for row in reservations
                              if row.approval.approved_at < cutoff(day))
        incremental = sum(plan.planned_metres for plan in plans if plan.month == month)
        planned = planned_at(plans, cutoff(day)) if month <= report_date else sum(
            plan.planned_metres for plan in plans if plan.month <= month)
        result.append({"package": package.id, "layer": layer.id, "month": month,
                       "planned_increment_km": incremental / 1000, "planned_km": round(planned / 1000, 6),
                       "actual_km": actual / 1000 if month <= report_date else None,
                       "shortfall_km": round(max(0, planned - actual) / 1000, 6) if month <= report_date else None,
                       "delay_days": delay_days(plans, actual, day) if month <= report_date else None})
        month = end
    return result
