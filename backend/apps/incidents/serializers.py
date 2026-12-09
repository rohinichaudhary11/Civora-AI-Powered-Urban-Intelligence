import math
from datetime import datetime, timezone

from rest_framework import serializers

from .models import Incident

INCIDENT_CATEGORIES = {
    "Waterlogging",
    "Road Damage",
    "Garbage Accumulation",
    "Drainage Blockage",
    "Tree Fall",
    "Public Transport Disruption",
    "Other",
}
INCIDENT_SEVERITIES = {"Low", "Medium", "High", "Critical"}
INCIDENT_STATUSES = {"New", "AI Analysed", "Under Investigation", "Assigned", "In Progress", "Resolved"}


class IncidentReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incident
        fields = (
            "id", "incident_id", "title", "description", "incident_type", "state", "district", "city",
            "locality", "pincode", "latitude", "longitude", "reported_at", "severity", "status", "source",
            "confidence", "department", "rainfall_mm", "duplicate_group_id", "is_synthetic",
        )
        read_only_fields = fields


class IncidentWriteSerializer(serializers.ModelSerializer):
    source = serializers.CharField(required=False, default="Synthetic Demo Dataset", max_length=50)
    confidence = serializers.FloatField(required=False, default=0.0)
    department = serializers.CharField(required=False, default="Municipal Corporation", max_length=80)
    rainfall_mm = serializers.FloatField(required=False, default=0.0)
    is_synthetic = serializers.BooleanField(required=False, default=True)

    class Meta:
        model = Incident
        fields = (
            "incident_id", "title", "description", "incident_type", "state", "district", "city", "locality",
            "pincode", "latitude", "longitude", "reported_at", "severity", "status", "source", "confidence",
            "department", "rainfall_mm", "is_synthetic",
        )

    def validate_incident_id(self, value):
        return self._required_text(value, "incident_id", 32)

    def validate_title(self, value):
        value = self._required_text(value, "title", 180)
        if len(value) < 3:
            raise serializers.ValidationError("title must be at least 3 characters")
        return value

    def validate_description(self, value):
        value = self._required_text(value, "description", 5000)
        if len(value) < 10:
            raise serializers.ValidationError("description must be at least 10 characters")
        return value

    def validate_incident_type(self, value):
        value = self._required_text(value, "incident_type", 40)
        if value not in INCIDENT_CATEGORIES:
            raise serializers.ValidationError("incident_type is not supported")
        return value

    def validate_severity(self, value):
        value = self._required_text(value, "severity", 20)
        if value not in INCIDENT_SEVERITIES:
            raise serializers.ValidationError("severity is not supported")
        return value

    def validate_status(self, value):
        value = self._required_text(value, "status", 30)
        if value not in INCIDENT_STATUSES:
            raise serializers.ValidationError("status is not supported")
        return value

    def validate_pincode(self, value):
        if not value.isdigit() or len(value) != 6:
            raise serializers.ValidationError("pincode must contain six digits")
        return value

    def validate_reported_at(self, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise serializers.ValidationError("reported_at must include a timezone offset")
        if value > datetime.now(timezone.utc):
            raise serializers.ValidationError("reported_at cannot be in the future")
        return value

    def validate(self, attrs):
        for field in ("latitude", "longitude", "confidence", "rainfall_mm"):
            if field in attrs and not math.isfinite(attrs[field]):
                raise serializers.ValidationError({field: "must be a finite number"})
        if "latitude" in attrs and not -90 <= attrs["latitude"] <= 90:
            raise serializers.ValidationError({"latitude": "must be between -90 and 90"})
        if "longitude" in attrs and not -180 <= attrs["longitude"] <= 180:
            raise serializers.ValidationError({"longitude": "must be between -180 and 180"})
        if "confidence" in attrs and not 0 <= attrs["confidence"] <= 1:
            raise serializers.ValidationError({"confidence": "must be between 0 and 1"})
        return attrs

    @staticmethod
    def _required_text(value, field, max_length):
        if not isinstance(value, str) or not value.strip():
            raise serializers.ValidationError(f"{field} must not be empty")
        value = value.strip()
        if len(value) > max_length:
            raise serializers.ValidationError(f"{field} is too long")
        return value
