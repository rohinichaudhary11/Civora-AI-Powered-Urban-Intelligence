"""add knowledge document content hash"""
from alembic import op
import sqlalchemy as sa

revision = "0005_knowledge_hash"
down_revision = "0004_knowledge_base"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("knowledge_documents", sa.Column("content_hash", sa.String(64), nullable=True))
    op.create_index("ix_knowledge_documents_content_hash", "knowledge_documents", ["content_hash"], unique=True)

def downgrade() -> None:
    op.drop_index("ix_knowledge_documents_content_hash", table_name="knowledge_documents")
    op.drop_column("knowledge_documents", "content_hash")
