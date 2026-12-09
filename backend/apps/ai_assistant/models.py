from django.db import models

from apps.incidents.models import Incident


class AgentRun(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    incident = models.ForeignKey(Incident, db_column="incident_id", null=True, on_delete=models.SET_NULL, related_name="agent_runs")
    workflow = models.CharField(max_length=80)
    status = models.CharField(max_length=30, default="pending")
    input_payload = models.JSONField(default=dict)
    output_payload = models.JSONField(default=dict)
    requires_approval = models.BooleanField(default=True)
    created_at = models.DateTimeField(null=True)
    completed_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "agent_runs"


class AgentExecutionLog(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    run = models.ForeignKey(AgentRun, db_column="run_id", on_delete=models.CASCADE, related_name="logs")
    node_name = models.CharField(max_length=80)
    status = models.CharField(max_length=30)
    message = models.TextField()
    details = models.JSONField(default=dict)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "agent_execution_logs"


class ApprovalRequest(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    run = models.ForeignKey(AgentRun, db_column="run_id", on_delete=models.CASCADE, related_name="approvals")
    action_type = models.CharField(max_length=80)
    status = models.CharField(max_length=30, default="pending")
    requested_by = models.CharField(max_length=80, default="system")
    decided_by = models.CharField(max_length=80, null=True)
    decision_note = models.TextField(null=True)
    created_at = models.DateTimeField(null=True)
    decided_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "approval_requests"


class PortalAction(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    run = models.ForeignKey(AgentRun, db_column="run_id", null=True, on_delete=models.SET_NULL, related_name="portal_actions")
    incident_id = models.CharField(max_length=36, null=True)
    action_type = models.CharField(max_length=80)
    portal_reference = models.CharField(max_length=80, unique=True)
    status = models.CharField(max_length=30, default="submitted")
    payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(null=True)

    class Meta:
        managed = False
        db_table = "portal_actions"
