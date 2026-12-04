import csv
import io
from datetime import date
from decimal import Decimal, InvalidOperation
from rest_framework.exceptions import ValidationError
from apps.packages.models import Layer, Package

def parse_month(value):
    try:
        if len(value) != 7:
            raise ValueError
        return date.fromisoformat(value + "-01")
    except (ValueError, TypeError) as exc:
        raise ValidationError("Month must use YYYY-MM.") from exc


def parse_km(value):
    try:
        metres = Decimal(value) * 1000
        if not metres.is_finite() or metres < 0 or metres != metres.to_integral_value() or metres > 20000:
            raise ValueError
        return int(metres)
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValidationError("planned_km must be non-negative, at most 20, with up to three decimal places.") from exc


def read_plan_csv(upload):
    if upload.size > 1024 * 1024:
        raise ValidationError("CSV must be at most 1 MiB.")
    try:
        content = upload.read().decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValidationError("CSV must use UTF-8.") from exc
    reader = csv.DictReader(io.StringIO(content))
    required = ["package_code", "layer_code", "month", "planned_km"]
    if reader.fieldnames != required:
        raise ValidationError({"file": f"Required CSV header: {','.join(required)}"})
    packages = {row.code: row for row in Package.objects.all()}
    layers = {row.code: row for row in Layer.objects.all()}
    rows, seen = [], set()
    try:
        for line, values in enumerate(reader, 2):
            if line > 10001 or None in values or any(value is None for value in values.values()):
                raise ValidationError("CSV contains malformed rows or exceeds 10,000 rows.")
            package = packages.get(values["package_code"].strip())
            layer = layers.get(values["layer_code"].strip())
            if not package or not layer:
                raise ValidationError({"line": line, "message": "Unknown package or layer code."})
            month = parse_month(values["month"].strip())
            key = (package.id, layer.id, month)
            if key in seen:
                raise ValidationError({"line": line, "message": "Duplicate package-layer-month entry."})
            seen.add(key)
            rows.append({"package": package, "layer": layer, "month": month,
                         "planned_metres": parse_km(values["planned_km"].strip())})
    except csv.Error as exc:
        raise ValidationError("Malformed CSV.") from exc
    if not rows:
        raise ValidationError("CSV contains no plan rows.")
    return rows
