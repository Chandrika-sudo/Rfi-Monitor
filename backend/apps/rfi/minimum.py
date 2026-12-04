from rest_framework.exceptions import APIException
from apps.rfi.intervals import merge_ranges, missing_ranges, subtract_ranges
from apps.rfi.models import Inspection, Reservation

MIN_RFI_LENGTH = 100


class MinimumLengthError(APIException):
    status_code = 400
    default_code = "minimum_length"

    def __init__(self, length):
        self.detail = {"code": self.default_code,
            "message": f"An RFI must cover at least {MIN_RFI_LENGTH} metres unless it fills a gap between approved stretches.",
            "requested_length": length, "minimum_length": MIN_RFI_LENGTH}


def is_correction(revision):
    parent = revision.parent
    if parent is None or revision.revision == 0 or parent.rfi_id != revision.rfi_id:
        return False
    if parent.status not in {"REJECTED", "PARTLY_APPROVED"} or not parent.reason.strip():
        return False
    if not Inspection.objects.filter(revision=parent, inspected_at__isnull=False).exists():
        return False
    rejected = [(parent.start, parent.end)]
    if parent.status == "PARTLY_APPROVED":
        approved = Reservation.objects.filter(revision=parent, approval__isnull=False).values_list("start", "end")
        if not approved:
            return False
        rejected = subtract_ranges(rejected, approved)
    return (revision.start, revision.end) in rejected


def validate_minimum(revision):
    length = revision.end - revision.start
    if length >= MIN_RFI_LENGTH or is_correction(revision):
        return
    approved = Reservation.objects.filter(package_id=revision.rfi.package_id, layer_id=revision.rfi.layer_id,
                                           approval__isnull=False).values_list("start", "end")
    ranges = merge_ranges(approved)
    if ranges:
        gaps = missing_ranges((ranges[0][0], ranges[-1][1]), ranges)
        if (revision.start, revision.end) in gaps:
            return
    raise MinimumLengthError(length)
