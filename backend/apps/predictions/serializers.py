from rest_framework import serializers

from apps.incidents.models import MLPrediction


class MLPredictionSerializer(serializers.ModelSerializer):
    incident_id = serializers.CharField(source="incident.id", read_only=True)

    class Meta:
        model = MLPrediction
        fields = ("id", "incident_id", "model_name", "model_version", "predicted_category", "confidence", "alternatives", "is_synthetic_training", "created_at")
        read_only_fields = fields
