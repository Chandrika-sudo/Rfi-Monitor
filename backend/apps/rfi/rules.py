from rest_framework.exceptions import ValidationError
from apps.packages.models import Layer
from apps.common.errors import CoverageError
from apps.rfi.intervals import check_range, missing_ranges, range_data
from apps.rfi.models import Reservation
from apps.rfi.minimum import validate_minimum


def validate_bounds(package, start, end):
    try:
        check_range(start, end, (package.start, package.end))
    except ValueError as exc:
        raise ValidationError({"chainage": str(exc)}) from exc


def validate_coverage(package, layer, start, end):
    previous = Layer.objects.filter(position__lt=layer.position).order_by("-position").first()
    if previous is None:
        return
    approved = Reservation.objects.filter(package=package, layer=previous,
                                           approval__isnull=False).values_list("start", "end")
    missing = missing_ranges((start, end), approved)
    if missing:
        data = [range_data(left, right) for left, right in missing]
        message = " ".join(f"{previous.code} not approved on {item['start_display']} to "
                           f"{item['end_display']}." for item in data)
        raise CoverageError({"code": "missing_coverage", "message": message,
                               "layer_code": previous.code, "missing_ranges": data})


def validate_eligibility(revision, start=None, end=None, submission=False):
    start = revision.start if start is None else start
    end = revision.end if end is None else end
    validate_bounds(revision.rfi.package, start, end)
    validate_coverage(revision.rfi.package, revision.rfi.layer, start, end)
    if submission:
        validate_minimum(revision)
