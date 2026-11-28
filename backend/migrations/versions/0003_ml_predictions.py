"""add machine learning predictions"""
from alembic import op
import sqlalchemy as sa

revision = "0003_ml_predictions"
down_revision = "0002_data_sources"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table("ml_predictions", sa.Column("id", sa.String(36), primary_key=True), sa.Column("incident_id", sa.String(36), sa.ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False), sa.Column("model_name", sa.String(80), nullable=False), sa.Column("model_version", sa.String(30), nullable=False), sa.Column("predicted_category", sa.String(40), nullable=False), sa.Column("confidence", sa.Float(), nullable=False), sa.Column("alternatives", sa.JSON(), nullable=False), sa.Column("is_synthetic_training", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_ml_predictions_incident_id", "ml_predictions", ["incident_id"])

def downgrade() -> None:
    op.drop_table("ml_predictions")
