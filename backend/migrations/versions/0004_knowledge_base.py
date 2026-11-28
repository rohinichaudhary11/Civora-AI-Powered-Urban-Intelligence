"""add knowledge documents and chunks"""
from alembic import op
import sqlalchemy as sa

revision = "0004_knowledge_base"
down_revision = "0003_ml_predictions"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("knowledge_documents", sa.Column("id", sa.String(36), primary_key=True), sa.Column("title", sa.String(180), nullable=False), sa.Column("organisation", sa.String(120), nullable=False), sa.Column("category", sa.String(80), nullable=False), sa.Column("source_url", sa.String(255)), sa.Column("verification_status", sa.String(30), nullable=False), sa.Column("is_synthetic", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_table("knowledge_chunks", sa.Column("id", sa.String(36), primary_key=True), sa.Column("document_id", sa.String(36), sa.ForeignKey("knowledge_documents.id", ondelete="CASCADE"), nullable=False), sa.Column("chunk_index", sa.Integer(), nullable=False), sa.Column("content", sa.Text(), nullable=False), sa.Column("page_number", sa.Integer()))
    op.create_index("ix_knowledge_chunks_document_id", "knowledge_chunks", ["document_id"])

def downgrade() -> None:
    op.drop_table("knowledge_chunks")
    op.drop_table("knowledge_documents")
