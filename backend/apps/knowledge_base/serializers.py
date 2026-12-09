from rest_framework import serializers

from .models import KnowledgeDocument


class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = KnowledgeDocument
        fields = ("id", "title", "organisation", "category", "source_url", "verification_status", "is_synthetic", "created_at")
        read_only_fields = fields


class KnowledgeDocumentCreateSerializer(serializers.Serializer):
    title = serializers.CharField(min_length=3, max_length=180)
    organisation = serializers.CharField(min_length=2, max_length=120)
    category = serializers.CharField(min_length=2, max_length=80)
    content = serializers.CharField(min_length=20)
    source_url = serializers.URLField(required=False, allow_null=True, allow_blank=True)
    verification_status = serializers.CharField(default="Unverified", max_length=30)


class KnowledgeSearchSerializer(serializers.Serializer):
    query = serializers.CharField(min_length=3)
    limit = serializers.IntegerField(default=5, min_value=1, max_value=10)
