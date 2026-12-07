from datetime import datetime, timezone
from types import SimpleNamespace

from sqlalchemy.dialects import postgresql

from app.ml import duplicate_candidates
from app.models import Incident
from app.routes import dashboard_summary


def make_incident() -> Incident:
    return Incident(
        id="incident-1",
        incident_id="CV-OPT-0001",
        title="Blocked road",
        description="A blocked road requires duplicate detection testing.",
        incident_type="Road Damage",
        state="Uttar Pradesh",
        district="Meerut",
        city="Meerut",
        locality="Civil Lines",
        pincode="250001",
        latitude=28.9845,
        longitude=77.7064,
        reported_at=datetime.now(timezone.utc),
        severity="High",
        status="New",
        source="Test",
        confidence=0.9,
        department="Public Works Department",
        rainfall_mm=0,
        is_synthetic=True,
    )


def test_dashboard_summary_preserves_aggregate_values():
    class AggregateDb:
        def execute(self, _query):
            return self

        def one(self):
            return SimpleNamespace(total=12, active=9, critical=2, locations=5, risk_zones=3, pending=4, synthetic=True)

    result = dashboard_summary("Meerut", AggregateDb())

    assert result.active_incidents == 9
    assert result.critical_incidents == 2
    assert result.affected_locations == 5
    assert result.high_risk_zones == 3
    assert result.pending_actions == 4
    assert result.synthetic_data is True


def test_duplicate_detection_query_is_time_and_spatially_bounded():
    class EmptyResult:
        def all(self):
            return []

    class CaptureDb:
        query = None

        def scalars(self, query):
            self.query = query
            return EmptyResult()

    db = CaptureDb()
    assert duplicate_candidates(db, make_incident()) == []
    sql = str(db.query.compile(dialect=postgresql.dialect())).lower()

    assert "st_dwithin" in sql
    assert "reported_at" in sql
    assert "between" in sql
