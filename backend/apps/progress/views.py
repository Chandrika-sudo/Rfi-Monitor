from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from apps.common.access import visible_packages
from apps.packages.models import Layer
from apps.rfi.intervals import range_data
from apps.rfi.models import Reservation
from apps.rfi.query import visible_rfis
from .alerts import overdue_inspections, stuck_stretches
from .calculations import layer_progress, package_progress
from .serializers import ProgressQuery, ReportSerializer
from .timeline import get_timeline


@extend_schema(parameters=[ProgressQuery], responses=ReportSerializer)
class ProgressViewSet(viewsets.GenericViewSet):
    serializer_class = ReportSerializer

    def selection(self):
        data = ProgressQuery(data=self.request.query_params)
        data.is_valid(raise_exception=True)
        values = data.validated_data
        packages = visible_packages(self.request.user)
        layers = Layer.objects.all()
        if values.get("package"):
            packages = packages.filter(pk=values["package"])
        if values.get("layer"):
            layers = layers.filter(pk=values["layer"])
        return packages, layers, values.get("report_date", timezone.localdate())

    def report(self, rows):
        page = self.paginate_queryset(rows)
        return self.get_paginated_response(page)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        packages, layers, day = self.selection()
        return self.report([package_progress(package, day) for package in packages])

    @action(detail=False, methods=["get"])
    def layers(self, request):
        packages, layers, day = self.selection()
        return self.report([layer_progress(package, layer, day) for package in packages for layer in layers])

    @action(detail=False, methods=["get"])
    def timeline(self, request):
        packages, layers, day = self.selection()
        rows = []
        for package in packages:
            for layer in layers:
                rows.extend(get_timeline(package, layer, day))
        return self.report(rows)

    @action(detail=False, methods=["get"])
    def strip(self, request):
        packages, layers, day = self.selection()
        rows = Reservation.objects.filter(package__in=packages, layer__in=layers).select_related(
            "revision__rfi", "approval").order_by("package_id", "layer__position", "start")
        result = []
        for row in rows:
            own = request.user.role != "CONTRACTOR" or row.revision.rfi.owner_id == request.user.id
            result.append({"package": row.package_id, "layer": row.layer_id, **range_data(row.start, row.end),
                           "status": "APPROVED" if hasattr(row, "approval") else row.revision.status,
                           "rfi_id": row.revision_id if own else None,
                           "number": row.revision.number if own else None})
        return self.report(result)

    @action(detail=False, methods=["get"], url_path="stuck-stretches")
    def stuck(self, request):
        packages, layers, day = self.selection()
        rows = stuck_stretches(packages)
        allowed = set(layers.values_list("id", flat=True))
        if request.user.role == "CONTRACTOR":
            own = set(visible_rfis(request.user).values_list("id", flat=True))
            rows = [row for row in rows if row["rfi_id"] in own]
        return self.report([row for row in rows if row["layer"] in allowed])

    @action(detail=False, methods=["get"], url_path="overdue-inspections")
    def overdue(self, request):
        packages, layers, day = self.selection()
        query = visible_rfis(request.user).filter(rfi__package__in=packages, rfi__layer__in=layers)
        return self.report(overdue_inspections(query))
