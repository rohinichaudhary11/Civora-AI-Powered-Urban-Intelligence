from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from app.schemas import IncidentCreate


def valid_incident(**overrides):
    payload = {
        "incident_id": "CV-TEST-0001",
        "title": "Road damage near market",
        "description": "A large pothole is blocking one lane near the market.",
        "incident_type": "Road Damage",
        "locality": "Civil Lines",
        "pincode": "250001",
        "latitude": 28.9845,
        "longitude": 77.7064,
        "reported_at": datetime.now(timezone.utc) - timedelta(minutes=1),
        "severity": "High",
        "status": "New",
    }
    payload.update(overrides)
    return payload


def test_valid_incident_is_normalized_and_accepted():
    incident = IncidentCreate(**valid_incident(title="  Road damage near market  "))
    assert incident.title == "Road damage near market"
    assert incident.latitude == 28.9845


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title", "   "),
        ("description", "short"),
        ("description", "x" * 5001),
        ("incident_type", "Flooding-ish"),
        ("severity", "Urgent"),
        ("status", "Closed"),
    ],
)
def test_invalid_text_enums_and_description_are_rejected(field, value):
    with pytest.raises(ValidationError) as error:
        IncidentCreate(**valid_incident(**{field: value}))
    assert field in str(error.value)


@pytest.mark.parametrize(
    ("field", "value"),
    [("latitude", -91), ("latitude", 91), ("longitude", -181), ("longitude", 181)],
)
def test_coordinates_must_be_in_geographical_ranges(field, value):
    with pytest.raises(ValidationError) as error:
        IncidentCreate(**valid_incident(**{field: value}))
    assert field in str(error.value)


@pytest.mark.parametrize("field", ["title", "description", "incident_type", "latitude", "reported_at", "severity"])
def test_required_fields_reject_missing_and_null_values(field):
    payload = valid_incident()
    payload.pop(field)
    with pytest.raises(ValidationError):
        IncidentCreate(**payload)
    with pytest.raises(ValidationError):
        IncidentCreate(**valid_incident(**{field: None}))


def test_reported_at_requires_timezone_and_cannot_be_future():
    with pytest.raises(ValidationError, match="timezone"):
        IncidentCreate(**valid_incident(reported_at="2026-01-01T12:00:00"))
    with pytest.raises(ValidationError, match="future"):
        IncidentCreate(**valid_incident(reported_at=datetime.now(timezone.utc) + timedelta(minutes=1)))


def test_malformed_coordinates_are_rejected():
    with pytest.raises(ValidationError):
        IncidentCreate(**valid_incident(latitude="not-a-number"))
