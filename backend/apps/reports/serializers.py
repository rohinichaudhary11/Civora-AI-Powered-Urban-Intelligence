from rest_framework import serializers

from .models import Complaint


class ComplaintSerializer(serializers.ModelSerializer):
    class Meta:
        model = Complaint
        fields = ("id", "complaint_number", "category", "description", "latitude", "longitude", "status", "created_at", "updated_at")
        read_only_fields = ("id", "complaint_number", "status", "created_at", "updated_at")


class ComplaintStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=("Submitted", "Under Review", "Assigned", "In Progress", "Resolved", "Rejected"))
    internal_remarks = serializers.CharField(required=False, allow_null=True, max_length=2000)
