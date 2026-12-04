from apps.packages.models import Layer
from apps.rfi.intervals import union_length
from apps.rfi.models import Reservation
from .dates import cutoff
from .delay import delay_days, planned_at
from .models import MonthlyPlan
def approved_ranges(package, layer, report_date):
    return Reservation.objects.filter(package=package, layer=layer,
        approval__approved_at__lt=cutoff(report_date)).values_list("start", "end")


def layer_progress(package, layer, report_date):
    actual = union_length(approved_ranges(package, layer, report_date))
    plans = list(MonthlyPlan.objects.filter(package=package, layer=layer))
    planned = planned_at(plans, cutoff(report_date))
    return {"package": package.id, "package_code": package.code, "layer": layer.id,
            "layer_code": layer.code, "report_date": report_date, "actual_metres": actual,
            "actual_km": actual / 1000, "planned_km": round(planned / 1000, 6),
            "shortfall_km": round(max(0, planned - actual) / 1000, 6),
            "completion_percent": round(actual * 100 / (package.end - package.start), 2),
            "delay_days": delay_days(plans, actual, report_date)}


def package_progress(package, report_date):
    layers = [layer_progress(package, layer, report_date) for layer in Layer.objects.all()]
    total = sum(layer["actual_metres"] for layer in layers)
    return {"package": package.id, "package_code": package.code, "layers": layers,
            "actual_layer_km": total / 1000,
            "completion_percent": round(total * 100 / ((package.end - package.start) * len(layers)), 2)
            if layers else 0}
