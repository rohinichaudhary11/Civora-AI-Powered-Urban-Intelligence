from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import main
from app.db import get_db
from app.models import Incident


main.app.router.on_startup.clear()
client = TestClient(main.app)


def incident(index: int) -> Incident:
    return Incident(
        id=f"id-{index}",
        incident_id=f"CV-PAGE-{index:04d}",
        title=f"Incident {index}",
        description="A sufficiently detailed incident description.",
        incident_type="Road Damage",
        state="Uttar Pradesh",
        district="Meerut",
        city="Meerut",
        locality="Civil Lines",
        pincode="250001",
        latitude=28.9845,
        longitude=77.7064,
        reported_at=datetime.now(timezone.utc) - timedelta(minutes=index),
        severity="Medium",
        status="New",
        source="Test",
        confidence=0.9,
        department="Public Works Department",
        rainfall_mm=0,
        is_synthetic=True,
    )


class Result:
    def __init__(self, rows):
        self.rows = rows

    def all(self):
        return self.rows


class PagingDb:
    def __init__(self, total=5):
        self.total = total
        self.rows = [incident(index) for index in range(total)]

    def scalar(self, _query):
        return self.total

    def scalars(self, query):
        offset = query._offset_clause.value if query._offset_clause is not None else 0
        limit = query._limit_clause.value if query._limit_clause is not None else len(self.rows)
        return Result(self.rows[offset:offset + limit])


def override_db():
    yield PagingDb()


def test_incident_listing_returns_page_metadata_and_sorted_page():
    main.app.dependency_overrides[get_db] = override_db
    try:
        response = client.get("/api/v1/incidents?page=2&page_size=2")
    finally:
        main.app.dependency_overrides.clear()

    body = response.json()
    assert response.status_code == 200
    assert [item["incident_id"] for item in body["items"]] == ["CV-PAGE-0002", "CV-PAGE-0003"]
    assert body["total"] == 5
    assert body["page"] == 2
    assert body["page_size"] == 2
    assert body["total_pages"] == 3


def test_map_listing_uses_the_same_paginated_envelope():
    main.app.dependency_overrides[get_db] = override_db
    try:
        response = client.get("/api/v1/maps/incidents?page=3&page_size=2&severity=Medium")
    finally:
        main.app.dependency_overrides.clear()

    body = response.json()
    assert response.status_code == 200
    assert len(body["items"]) == 1
    assert body["page"] == 3
    assert body["total_pages"] == 3


def test_map_listing_accepts_server_side_radius_filter():
    main.app.dependency_overrides[get_db] = override_db
    try:
        response = client.get("/api/v1/maps/incidents?latitude=28.9845&longitude=77.7064&radius_km=25")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["page"] == 1


def test_empty_incident_page_returns_empty_items_and_zero_pages():
    def empty_db():
        yield PagingDb(total=0)

    main.app.dependency_overrides[get_db] = empty_db
    try:
        response = client.get("/api/v1/incidents?page=1&page_size=10")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0
    assert response.json()["total_pages"] == 0


def test_invalid_page_parameters_return_validation_errors():
    for query in ("page=0", "page_size=0", "page_size=501"):
        response = client.get(f"/api/v1/incidents?{query}")
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "VALIDATION_ERROR"
