from rest_framework import serializers

from apps.core.models import DataSource, DataSyncLog


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = ("key", "name", "category", "status", "integration_method", "source_url", "attribution", "record_count", "freshness", "last_sync_at", "enabled", "is_synthetic")
        read_only_fields = fields


class DataSyncLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSyncLog
        fields = ("id", "status", "records_seen", "message", "started_at", "completed_at")
        read_only_fields = fields
