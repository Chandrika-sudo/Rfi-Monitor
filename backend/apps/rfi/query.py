from rest_framework.exceptions import ValidationError
from apps.common.access import visible_packages
from .models import Revision
from .intervals import check_range, parse_chainage


def visible_rfis(user, include_deleted=False):
    query = Revision.objects.select_related("rfi", "inspection").filter(
        rfi__package__in=visible_packages(user))
    if not include_deleted:
        query = query.filter(deleted_at__isnull=True)
    return query.filter(rfi__owner=user) if user.role == "CONTRACTOR" else query


def filter_rfis(query, params):
    for name, field in {"package": "rfi__package_id", "layer": "rfi__layer_id",
                        "status": "status", "original_id": "rfi_id"}.items():
        if params.get(name):
            if name != "status" and not params[name].isdigit():
                raise ValidationError({name: "Use a numeric ID."})
            query = query.filter(**{field: params[name]})
    if "start" in params or "end" in params:
        try:
            start = parse_chainage(params.get("start"))
            end = parse_chainage(params.get("end"))
            check_range(start, end)
        except ValueError as exc:
            raise ValidationError({"chainage": str(exc)}) from exc
        query = query.filter(start__lt=end, end__gt=start)
    return query
