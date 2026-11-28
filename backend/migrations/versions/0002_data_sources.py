"""add data source registry and sync logs"""
from alembic import op
import sqlalchemy as sa

revision = "0002_data_sources"
down_revision = "0001_create_incidents"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("data_sources", sa.Column("id", sa.String(36), primary_key=True), sa.Column("key", sa.String(50), nullable=False, unique=True), sa.Column("name", sa.String(100), nullable=False), sa.Column("category", sa.String(50), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("integration_method", sa.String(80), nullable=False), sa.Column("source_url", sa.String(255)), sa.Column("attribution", sa.Text()), sa.Column("record_count", sa.Integer(), nullable=False), sa.Column("freshness", sa.String(40), nullable=False), sa.Column("last_sync_at", sa.DateTime(timezone=True)), sa.Column("enabled", sa.Boolean(), nullable=False), sa.Column("is_synthetic", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_data_sources_key", "data_sources", ["key"], unique=True)
    op.create_table("data_sync_logs", sa.Column("id", sa.String(36), primary_key=True), sa.Column("data_source_id", sa.String(36), sa.ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False), sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.Column("completed_at", sa.DateTime(timezone=True)), sa.Column("status", sa.String(30), nullable=False), sa.Column("records_seen", sa.Integer(), nullable=False), sa.Column("message", sa.Text(), nullable=False))
    op.create_index("ix_data_sync_logs_data_source_id", "data_sync_logs", ["data_source_id"])

def downgrade() -> None:
    op.drop_table("data_sync_logs")
    op.drop_index("ix_data_sources_key", table_name="data_sources")
    op.drop_table("data_sources")
