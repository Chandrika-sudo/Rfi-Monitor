from datetime import timedelta
from math import ceil
from .dates import cutoff, day_time, next_month


def planned_at(plans, instant):
    total = 0
    for plan in plans:
        start, end = day_time(plan.month), day_time(next_month(plan.month))
        if instant >= end:
            total += plan.planned_metres
        elif instant > start:
            total += plan.planned_metres * (instant - start).total_seconds() / (end - start).total_seconds()
    return total

def delay_days(plans, actual, report_date):
    plans = sorted(plans, key=lambda plan: plan.month)
    if not plans or sum(plan.planned_metres for plan in plans) == 0:
        return None
    instant = cutoff(report_date)
    if actual >= planned_at(plans, instant):
        return 0
    completed = 0
    target = day_time(plans[0].month)
    for plan in plans:
        if actual <= completed:
            break
        if plan.planned_metres and actual <= completed + plan.planned_metres:
            start, end = day_time(plan.month), day_time(next_month(plan.month))
            target = start + timedelta(seconds=(end - start).total_seconds() *
                                       (actual - completed) / plan.planned_metres)
            break
        completed += plan.planned_metres
        target = day_time(next_month(plan.month))
    final = day_time(next_month(plans[-1].month))
    return max(0, ceil((min(instant, final) - target).total_seconds() / 86400))
