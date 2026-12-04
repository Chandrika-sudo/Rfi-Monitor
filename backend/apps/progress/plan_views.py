from drf_spectacular.utils import extend_schema
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import JSONParser, MultiPartParser
from rest_framework.response import Response
from apps.common.access import visible_packages
from .models import MonthlyPlan
from .plan_import import read_plan_csv
from .plan_services import delete_plan, import_plans, update_plan
from .serializers import PlanEdit, PlanInput, PlanSerializer, PlanUpload


class PlanViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    serializer_class = PlanSerializer
    parser_classes = [JSONParser, MultiPartParser]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return MonthlyPlan.objects.none()
        query = MonthlyPlan.objects.filter(package__in=visible_packages(self.request.user))
        for name in ("package", "layer"):
            value = self.request.query_params.get(name)
            if value and value.isdigit():
                query = query.filter(**{name + "_id": value})
        return query

    @extend_schema(request=PlanInput, responses={201: PlanSerializer})
    def create(self, request):
        data = PlanInput(data=request.data)
        data.is_valid(raise_exception=True)
        plans = import_plans(request.user, [data.validated_data])
        return Response(PlanSerializer(plans[0]).data, status=201)

    @extend_schema(request=PlanEdit)
    def partial_update(self, request, pk=None):
        plan = self.get_object()
        data = PlanEdit(data=request.data)
        data.is_valid(raise_exception=True)
        return Response(PlanSerializer(update_plan(request.user, plan.id, data.validated_data)).data)

    def destroy(self, request, pk=None):
        delete_plan(request.user, self.get_object().id)
        return Response(status=204)

    @extend_schema(request=PlanUpload, responses={201: PlanSerializer(many=True)})
    @action(detail=False, methods=["post"], url_path="import")
    def import_csv(self, request):
        data = PlanUpload(data=request.data)
        data.is_valid(raise_exception=True)
        rows = read_plan_csv(data.validated_data["file"])
        plans = import_plans(request.user, rows)
        return Response(PlanSerializer(plans, many=True).data, status=201)
