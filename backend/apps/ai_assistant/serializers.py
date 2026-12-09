from rest_framework import serializers

from .models import AgentExecutionLog, AgentRun


class AgentRunRequestSerializer(serializers.Serializer):
    incident_id = serializers.CharField(required=False, allow_null=True)
    workflow = serializers.CharField(default="incident-investigation", min_length=3, max_length=80)
    auto_approve = serializers.BooleanField(default=False)


class ApprovalDecisionSerializer(serializers.Serializer):
    approved = serializers.BooleanField()
    decided_by = serializers.CharField(default="operator", min_length=2, max_length=80)
    note = serializers.CharField(default="", max_length=500)


class AgentRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentRun
        fields = ("id", "workflow", "status", "requires_approval", "input_payload", "output_payload", "created_at", "completed_at")
        read_only_fields = fields


class AgentLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AgentExecutionLog
        fields = ("node_name", "status", "message", "details", "created_at")
        read_only_fields = fields
