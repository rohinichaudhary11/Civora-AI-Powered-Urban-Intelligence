"""backfill incident points and add a PostGIS spatial index"""
from alembic import op


revision = "0009_incident_spatial_index"
down_revision = "0008_security_citizen_services"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("UPDATE incidents SET location = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography WHERE location IS NULL")
    op.create_index("ix_incidents_state_city_reported_at", "incidents", ["state", "city", "reported_at"])
    op.create_index("ix_incidents_location_gist", "incidents", ["location"], postgresql_using="gist")


def downgrade() -> None:
    op.drop_index("ix_incidents_location_gist", table_name="incidents")
    op.drop_index("ix_incidents_state_city_reported_at", table_name="incidents")
