"""invitations, password recovery and citizen complaints"""
from alembic import op
import sqlalchemy as sa

revision = "0008_security_citizen_services"
down_revision = "0007_auth_rbac"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("user_invitations", sa.Column("id", sa.String(36), primary_key=True), sa.Column("email", sa.String(255), nullable=False), sa.Column("role_id", sa.String(36), sa.ForeignKey("roles.id"), nullable=False), sa.Column("token_hash", sa.String(64), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("invited_by", sa.String(36), sa.ForeignKey("users.id"), nullable=False), sa.Column("used_at", sa.DateTime(timezone=True)), sa.Column("revoked_at", sa.DateTime(timezone=True)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    for name, column in [("ix_user_invitations_email", "email"), ("ix_user_invitations_role_id", "role_id"), ("ix_user_invitations_token_hash", "token_hash"), ("ix_user_invitations_expires_at", "expires_at"), ("ix_user_invitations_invited_by", "invited_by")]: op.create_index(name, "user_invitations", [column])
    op.create_table("password_reset_tokens", sa.Column("id", sa.String(36), primary_key=True), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("token_hash", sa.String(64), nullable=False, unique=True), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("used_at", sa.DateTime(timezone=True)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    for name, column in [("ix_password_reset_tokens_user_id", "user_id"), ("ix_password_reset_tokens_token_hash", "token_hash"), ("ix_password_reset_tokens_expires_at", "expires_at")]: op.create_index(name, "password_reset_tokens", [column])
    op.create_table("complaints", sa.Column("id", sa.String(36), primary_key=True), sa.Column("complaint_number", sa.String(40), nullable=False, unique=True), sa.Column("citizen_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False), sa.Column("category", sa.String(80), nullable=False), sa.Column("description", sa.Text(), nullable=False), sa.Column("latitude", sa.Float()), sa.Column("longitude", sa.Float()), sa.Column("status", sa.String(30), nullable=False, server_default="Submitted"), sa.Column("internal_remarks", sa.Text()), sa.Column("assigned_department", sa.String(120)), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    for name, column in [("ix_complaints_complaint_number", "complaint_number"), ("ix_complaints_citizen_id", "citizen_id"), ("ix_complaints_category", "category"), ("ix_complaints_status", "status"), ("ix_complaints_created_at", "created_at")]: op.create_index(name, "complaints", [column])
    op.create_table("complaint_attachments", sa.Column("id", sa.String(36), primary_key=True), sa.Column("complaint_id", sa.String(36), sa.ForeignKey("complaints.id", ondelete="CASCADE"), nullable=False), sa.Column("original_name", sa.String(255), nullable=False), sa.Column("stored_path", sa.String(500), nullable=False), sa.Column("content_type", sa.String(100), nullable=False), sa.Column("size_bytes", sa.Integer(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_complaint_attachments_complaint_id", "complaint_attachments", ["complaint_id"])

def downgrade() -> None:
    op.drop_table("complaint_attachments")
    op.drop_table("complaints")
    op.drop_table("password_reset_tokens")
    op.drop_table("user_invitations")
