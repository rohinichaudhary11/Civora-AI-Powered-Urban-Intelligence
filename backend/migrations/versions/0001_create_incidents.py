"""create incidents table"""
from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geography

revision = "0001_create_incidents"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.create_table("incidents", sa.Column("id", sa.String(36), primary_key=True), sa.Column("incident_id", sa.String(32), nullable=False, unique=True), sa.Column("title", sa.String(180), nullable=False), sa.Column("description", sa.Text(), nullable=False), sa.Column("incident_type", sa.String(40), nullable=False), sa.Column("state", sa.String(80), nullable=False), sa.Column("district", sa.String(80), nullable=False), sa.Column("city", sa.String(80), nullable=False), sa.Column("locality", sa.String(100), nullable=False), sa.Column("pincode", sa.String(6), nullable=False), sa.Column("latitude", sa.Float(), nullable=False), sa.Column("longitude", sa.Float(), nullable=False), sa.Column("location", Geography(geometry_type="POINT", srid=4326)), sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False), sa.Column("severity", sa.String(20), nullable=False), sa.Column("status", sa.String(30), nullable=False), sa.Column("source", sa.String(50), nullable=False), sa.Column("confidence", sa.Float(), nullable=False), sa.Column("department", sa.String(80), nullable=False), sa.Column("rainfall_mm", sa.Float(), nullable=False), sa.Column("duplicate_group_id", sa.String(36)), sa.Column("is_synthetic", sa.Boolean(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()))
    op.create_index("ix_incidents_city_reported_at", "incidents", ["city", "reported_at"])
    op.create_index("ix_incidents_type_severity", "incidents", ["incident_type", "severity"])

def downgrade() -> None:
    op.drop_table("incidents")
