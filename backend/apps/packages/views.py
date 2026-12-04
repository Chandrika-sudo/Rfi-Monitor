from apps.common.access import AdminOnly, AdminWrite, visible_packages
from apps.common.views import ConfigViewSet, MembershipDelete
from .models import Layer, Membership, Package
from .serializers import LayerSerializer, MembershipSerializer, PackageSerializer


class PackageViewSet(ConfigViewSet):
    serializer_class = PackageSerializer
    permission_classes = [AdminWrite]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Package.objects.none()
        return visible_packages(self.request.user)


class LayerViewSet(ConfigViewSet):
    queryset = Layer.objects.all()
    serializer_class = LayerSerializer
    permission_classes = [AdminWrite]


class MembershipViewSet(MembershipDelete, ConfigViewSet):
    queryset = Membership.objects.order_by("id")
    serializer_class = MembershipSerializer
    permission_classes = [AdminOnly]
    http_method_names = ["get", "post", "delete", "head", "options"]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return Membership.objects.none()
        return self.queryset.filter(package__in=visible_packages(self.request.user))
