from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.common.access import AdminOnly
from apps.rfi.models import Reservation, Revision
from apps.rfi.query import filter_rfis
from apps.rfi.serializers import RevisionSerializer
from .archive_serializers import ArchiveRfiSerializer
from .models import Package
from .serializers import PackageSerializer


class ArchiveViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Package.objects.filter(archived_at__isnull=False)
    serializer_class = PackageSerializer
    permission_classes = [AdminOnly]

    @extend_schema(responses=RevisionSerializer(many=True))
    @action(detail=True, methods=["get"])
    def rfis(self, request, pk=None):
        package = self.get_object()
        query = Revision.objects.filter(rfi__package=package).select_related("rfi", "inspection")
        rows = self.paginate_queryset(filter_rfis(query, request.query_params))
        return self.get_paginated_response(RevisionSerializer(rows, many=True).data)

    @extend_schema(responses=ArchiveRfiSerializer, parameters=[OpenApiParameter("revision_id", int, location=OpenApiParameter.PATH)])
    @action(detail=True, methods=["get"], url_path=r"rfis/(?P<revision_id>[0-9]+)")
    def rfi(self, request, pk=None, revision_id=None):
        package = self.get_object()
        row = get_object_or_404(Revision.objects.select_related("rfi", "inspection"), pk=revision_id, rfi__package=package)
        history = row.rfi.revisions.select_related("rfi", "inspection").order_by("revision")
        approved = Reservation.objects.filter(revision=row, approval__isnull=False).values("start", "end").first()
        return Response({"package": PackageSerializer(package).data, "revision": RevisionSerializer(row).data,
                         "history": RevisionSerializer(history, many=True).data, "approved": approved})
