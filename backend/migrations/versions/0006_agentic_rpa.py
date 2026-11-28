"""agentic workflows, approvals and simulated portal actions"""
from alembic import op
import sqlalchemy as sa
from uuid import uuid4

revision = "0006_agentic_rpa"
down_revision = "0005_knowledge_hash"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("agent_runs", sa.Column("id", sa.String(36), primary_key=True), sa.Column("incident_id", sa.String(36), sa.ForeignKey("incidents.id", ondelete="SET NULL")), sa.Column("workflow", sa.String(80), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("input_payload", sa.JSON(), nullable=False), sa.Column("output_payload", sa.JSON(), nullable=False), sa.Column("requires_approval", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("completed_at", sa.DateTime(timezone=True)))
    op.create_index("ix_agent_runs_incident_id", "agent_runs", ["incident_id"])
    op.create_index("ix_agent_runs_workflow", "agent_runs", ["workflow"])
    op.create_index("ix_agent_runs_status", "agent_runs", ["status"])
    op.create_table("agent_execution_logs", sa.Column("id", sa.String(36), primary_key=True), sa.Column("run_id", sa.String(36), sa.ForeignKey("agent_runs.id", ondelete="CASCADE")), sa.Column("node_name", sa.String(80), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("message", sa.Text(), nullable=False), sa.Column("details", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_agent_execution_logs_run_id", "agent_execution_logs", ["run_id"])
    op.create_table("approval_requests", sa.Column("id", sa.String(36), primary_key=True), sa.Column("run_id", sa.String(36), sa.ForeignKey("agent_runs.id", ondelete="CASCADE")), sa.Column("action_type", sa.String(80), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("requested_by", sa.String(80), nullable=False), sa.Column("decided_by", sa.String(80)), sa.Column("decision_note", sa.Text()), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_approval_requests_run_id", "approval_requests", ["run_id"])
    op.create_index("ix_approval_requests_status", "approval_requests", ["status"])
    op.create_table("portal_actions", sa.Column("id", sa.String(36), primary_key=True), sa.Column("run_id", sa.String(36), sa.ForeignKey("agent_runs.id", ondelete="SET NULL")), sa.Column("incident_id", sa.String(36)), sa.Column("action_type", sa.String(80), nullable=False), sa.Column("portal_reference", sa.String(80), nullable=False, unique=True), sa.Column("status", sa.String(30), nullable=False), sa.Column("payload", sa.JSON(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_portal_actions_run_id", "portal_actions", ["run_id"])
    op.create_index("ix_portal_actions_incident_id", "portal_actions", ["incident_id"])
    op.create_index("ix_portal_actions_portal_reference", "portal_actions", ["portal_reference"])

def downgrade() -> None:
    op.drop_table("portal_actions"); op.drop_table("approval_requests"); op.drop_table("agent_execution_logs"); op.drop_table("agent_runs")
