from rest_framework import mixins, viewsets
from .admin_service import delete_config, save_config


class ConfigViewSet(mixins.CreateModelMixin, mixins.UpdateModelMixin,
                    mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    def perform_create(self, serializer):
        save_config(self.request.user, serializer)

    def perform_update(self, serializer):
        save_config(self.request.user, serializer)


class MembershipDelete(mixins.DestroyModelMixin):
    def perform_destroy(self, instance):
        delete_config(self.request.user, instance)
