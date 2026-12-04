from drf_spectacular.utils import extend_schema
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from . import serializers as inputs
from .models import Revision
from .deletion_view import DraftDeletionMixin
from .query import filter_rfis, visible_rfis
from .services.approval import approve_rfi
from .services.drafts import create_rfi, edit_draft
from .services.workflow import inspect_rfi, reject_rfi, resubmit_rfi, schedule_rfi, submit_rfi


class RFIViewSet(DraftDeletionMixin, mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = inputs.RevisionSerializer

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Revision.objects.none()
        query = visible_rfis(self.request.user, include_deleted=self.request.method not in {"GET", "HEAD", "OPTIONS"})
        return filter_rfis(query, self.request.query_params)

    @extend_schema(request=inputs.DraftSerializer, responses={201: inputs.RevisionSerializer})
    def create(self, request):
        data = inputs.DraftSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        revision = create_rfi(request.user, **data.validated_data)
        return Response(self.get_serializer(revision).data, status=status.HTTP_201_CREATED)

    @extend_schema(request=inputs.EditSerializer)
    def partial_update(self, request, pk=None):
        return self.run_action(request, inputs.EditSerializer, edit_draft)

    def run_action(self, request, serializer, service, created=False):
        revision = self.get_object()
        data = serializer(data=request.data)
        data.is_valid(raise_exception=True)
        result = service(request.user, revision.pk, **data.validated_data)
        return Response(self.get_serializer(result).data, status=201 if created else 200)

    @extend_schema(request=inputs.VersionSerializer)
    @action(detail=True, methods=["post"])
    def submit(self, request, pk=None):
        return self.run_action(request, inputs.VersionSerializer, submit_rfi)

    @extend_schema(request=inputs.ScheduleSerializer)
    @action(detail=True, methods=["post"])
    def schedule(self, request, pk=None):
        return self.run_action(request, inputs.ScheduleSerializer, schedule_rfi)

    @extend_schema(request=inputs.InspectSerializer)
    @action(detail=True, methods=["post"])
    def inspect(self, request, pk=None):
        return self.run_action(request, inputs.InspectSerializer, inspect_rfi)

    @extend_schema(request=inputs.VersionSerializer)
    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self.run_action(request, inputs.VersionSerializer, approve_rfi)

    @extend_schema(request=inputs.RejectSerializer)
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self.run_action(request, inputs.RejectSerializer, reject_rfi)

    @extend_schema(request=inputs.PartialSerializer)
    @action(detail=True, methods=["post"], url_path="partial-approve")
    def partial_approve(self, request, pk=None):
        return self.run_action(request, inputs.PartialSerializer, approve_rfi)

    @extend_schema(request=inputs.VersionSerializer, responses={201: inputs.RevisionSerializer})
    @action(detail=True, methods=["post"])
    def resubmit(self, request, pk=None):
        return self.run_action(request, inputs.VersionSerializer, resubmit_rfi, created=True)

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        revision = self.get_object()
        query = visible_rfis(request.user).filter(rfi_id=revision.rfi_id).order_by("revision")
        page = self.paginate_queryset(query)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)
