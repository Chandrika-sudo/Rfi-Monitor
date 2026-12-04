from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from apps.common.access import require_role
from .serializers import VersionSerializer
from .services.deletion import delete_draft

DELETE_SCHEMA = {
    "operationId": "v1_rfis_destroy", "tags": ["v1"], "security": [{"jwtAuth": []}],
    "parameters": [{"name": "id", "in": "path", "required": True, "schema": {"type": "integer"}}],
    "requestBody": {"required": True, "content": {"application/json": {"schema": {
        "type": "object", "required": ["version"], "additionalProperties": False,
        "properties": {"version": {"type": "integer", "minimum": 1}},
    }}}},
    "responses": {"200": {"description": "Soft-deleted original draft", "content": {
        "application/json": {"schema": {"$ref": "#/components/schemas/Revision"}},
    }}},
}


class DraftDeletionMixin:
    @extend_schema(operation=DELETE_SCHEMA)
    def destroy(self, request, pk=None):
        require_role(request.user, "CONTRACTOR")
        revision = self.get_object()
        data = VersionSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        deleted = delete_draft(request.user, revision.id, **data.validated_data)
        return Response(self.get_serializer(deleted).data)
