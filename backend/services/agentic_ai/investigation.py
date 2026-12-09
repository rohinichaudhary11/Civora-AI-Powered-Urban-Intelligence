from datetime import datetime, timezone
from uuid import uuid4

from app.agentic import build_investigation_graph
from apps.ai_assistant.models import AgentExecutionLog, AgentRun, ApprovalRequest
from apps.incidents.models import Incident


def log(run, node, status, message, details=None):
    AgentExecutionLog.objects.create(id=str(uuid4()), run=run, node_name=node, status=status, message=message, details=details or {}, created_at=datetime.now(timezone.utc))


def start_investigation(incident_id=None, workflow="incident-investigation", auto_approve=False):
    incident = Incident.objects.filter(incident_id=incident_id).first() if incident_id else None
    if incident_id and incident is None:
        raise ValueError("Incident not found")
    run = AgentRun.objects.create(id=str(uuid4()), incident=incident, workflow=workflow, status="running", input_payload={"incident_id": incident_id, "workflow": workflow, "auto_approve": auto_approve}, output_payload={}, requires_approval=not auto_approve, created_at=datetime.now(timezone.utc))
    log(run, "supervisor", "completed", "Supervisor accepted the investigation request.", {"agent": "supervisor"})
    context = {"incident_id": incident.incident_id, "title": incident.title, "severity": incident.severity, "department": incident.department} if incident else {"scope": "city"}
    log(run, "evidence", "completed", "Collected source-grounded incident context.", context)
    output = {"summary": "Investigation prepared from persisted incident evidence.", "evidence": context, "answer_status": "source-grounded", "citations": [incident.incident_id] if incident else []}
    run.output_payload = output
    if auto_approve:
        run.status = "completed"
        run.completed_at = datetime.now(timezone.utc)
        log(run, "action", "completed", "No human approval required for this run.")
    else:
        run.status = "awaiting_approval"
        ApprovalRequest.objects.create(id=str(uuid4()), run=run, action_type="municipal-action", status="pending", requested_by="system", created_at=datetime.now(timezone.utc))
        log(run, "approval", "waiting", "Human approval is required before any municipal action.")
    run.save(update_fields=["output_payload", "status", "completed_at"])
    return run


def decide_run(run_id, approved, decided_by="operator", note=""):
    run = AgentRun.objects.filter(id=run_id).first()
    if run is None:
        raise ValueError("Agent run not found")
    approval = run.approvals.filter(status="pending").first()
    if approval is None:
        raise ValueError("No pending approval exists")
    now = datetime.now(timezone.utc)
    approval.status = "approved" if approved else "rejected"
    approval.decided_by = decided_by
    approval.decision_note = note
    approval.decided_at = now
    approval.save(update_fields=["status", "decided_by", "decision_note", "decided_at"])
    run.status = "completed" if approved else "rejected"
    run.completed_at = now
    log(run, "approval", approval.status, f"Human approval {approval.status} by {decided_by}.")
    run.save(update_fields=["status", "completed_at"])
    return run
