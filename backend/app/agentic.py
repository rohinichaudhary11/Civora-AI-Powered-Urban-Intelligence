from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import AgentExecutionLog, AgentRun, ApprovalRequest, Incident
from .schemas import AgentRunRequest

try:
    from typing import TypedDict
    from langgraph.graph import END, StateGraph
except ImportError:
    TypedDict = None
    StateGraph = None
    END = "__end__"

def build_investigation_graph():
    """Build the conditional supervisor -> evidence -> approval graph."""
    if StateGraph is None:
        return None
    class State(TypedDict, total=False):
        approved: bool
        status: str
    graph = StateGraph(State)
    graph.add_node("supervisor", lambda state: {"status": "supervised"})
    graph.add_node("evidence", lambda state: {"status": "evidence_collected"})
    graph.add_node("approval", lambda state: {"status": "approved" if state.get("approved") else "awaiting_approval"})
    graph.set_entry_point("supervisor"); graph.add_edge("supervisor", "evidence"); graph.add_edge("evidence", "approval"); graph.add_edge("approval", END)
    return graph.compile()

def _log(db: Session, run: AgentRun, node: str, status: str, message: str, details: dict | None = None) -> None:
    db.add(AgentExecutionLog(run_id=run.id, node_name=node, status=status, message=message, details=details or {}))

def start_investigation(db: Session, payload: AgentRunRequest) -> AgentRun:
    incident = db.scalar(select(Incident).where(Incident.incident_id == payload.incident_id)) if payload.incident_id else None
    if payload.incident_id and incident is None:
        raise ValueError("Incident not found")
    run = AgentRun(incident_id=incident.id if incident else None, workflow=payload.workflow, status="running", input_payload=payload.model_dump(), output_payload={}, requires_approval=not payload.auto_approve)
    db.add(run); db.flush()
    _log(db, run, "supervisor", "completed", "Supervisor accepted the investigation request.", {"agent": "supervisor"})
    context = {"incident_id": incident.incident_id, "title": incident.title, "severity": incident.severity, "department": incident.department} if incident else {"scope": "city"}
    _log(db, run, "evidence", "completed", "Collected source-grounded incident context.", context)
    output = {"summary": "Investigation prepared from persisted incident evidence.", "evidence": context, "answer_status": "source-grounded", "citations": [incident.incident_id] if incident else []}
    run.output_payload = output
    if payload.auto_approve:
        run.status = "completed"; run.completed_at = datetime.now(timezone.utc)
        _log(db, run, "action", "completed", "No human approval required for this run.")
    else:
        run.status = "awaiting_approval"
        db.add(ApprovalRequest(run_id=run.id, action_type="municipal-action", status="pending"))
        _log(db, run, "approval", "waiting", "Human approval is required before any municipal action.")
    db.commit(); db.refresh(run)
    return run

def decide_run(db: Session, run_id: str, approved: bool, decided_by: str, note: str) -> AgentRun:
    run = db.get(AgentRun, run_id)
    if run is None: raise ValueError("Agent run not found")
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.run_id == run_id, ApprovalRequest.status == "pending"))
    if approval is None: raise ValueError("No pending approval exists")
    now = datetime.now(timezone.utc)
    approval.status = "approved" if approved else "rejected"; approval.decided_by = decided_by; approval.decision_note = note; approval.decided_at = now
    run.status = "completed" if approved else "rejected"; run.completed_at = now
    _log(db, run, "approval", "approved" if approved else "rejected", f"Human approval {approval.status} by {decided_by}.")
    db.commit(); db.refresh(run)
    return run
