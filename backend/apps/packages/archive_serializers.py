from rest_framework import serializers
from apps.rfi.serializers import RevisionSerializer
from .serializers import PackageSerializer


class ArchiveRfiSerializer(serializers.Serializer):
    package = PackageSerializer()
    revision = RevisionSerializer()
    history = RevisionSerializer(many=True)
    approved = serializers.DictField(allow_null=True)
