from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app import main
from app.db import get_db
from app import routes
from app.auth import get_current_user


main.app.router.on_startup.clear()
client = TestClient(main.app)


class EmptyDb:
    def scalar(self, _query):
        return None


def override_db():
    yield EmptyDb()


def test_validation_errors_are_structured_and_field_specific():
    response = client.post("/api/v1/incidents", json={"title": ""}, headers={"X-Request-ID": "test-request"})

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert body["error"]["request_id"] == "test-request"
    assert any(item["field"] == "body.description" for item in body["error"]["details"])
    assert response.headers["X-Request-ID"] == "test-request"


def test_authentication_error_has_stable_code():
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "AUTHENTICATION_ERROR"
    assert "stack" not in response.text.lower()


def test_authorization_error_has_stable_code():
    class CitizenDb(EmptyDb):
        def get(self, model, _key):
            return type("RoleRow", (), {"role_name": "Citizen"})() if model.__name__ == "Role" else None

    def citizen_db():
        yield CitizenDb()

    main.app.dependency_overrides[get_db] = citizen_db
    main.app.dependency_overrides[get_current_user] = lambda: type("UserRow", (), {"role_id": "citizen-role"})()
    try:
        response = client.get("/api/v1/auth/users")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "AUTHORIZATION_ERROR"


def test_missing_resource_has_stable_code():
    main.app.dependency_overrides[get_db] = override_db
    try:
        response = client.get("/api/v1/incidents/does-not-exist")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "RESOURCE_NOT_FOUND"


def test_database_failures_are_safe_and_actionable():
    def failing_db():
        raise OperationalError("connection failed", {}, Exception("secret connection details"))
        yield

    main.app.dependency_overrides[get_db] = failing_db
    try:
        response = client.get("/api/v1/incidents")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"
    assert "secret connection details" not in response.text


def test_ml_failure_has_safe_service_error(monkeypatch):
    class IncidentDb(EmptyDb):
        def scalar(self, _query):
            return object()

    def incident_db():
        yield IncidentDb()

    def fail(*_args, **_kwargs):
        raise RuntimeError("model internals")

    monkeypatch.setattr(routes, "classify_incident", fail)
    main.app.dependency_overrides[get_db] = incident_db
    try:
        response = client.post("/api/v1/incidents/ABC/classify")
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "ML_PREDICTION_FAILED"
    assert "model internals" not in response.text


def test_rag_failure_has_safe_service_error(monkeypatch):
    def fail(*_args, **_kwargs):
        raise RuntimeError("vector store internals")

    monkeypatch.setattr(routes, "search_knowledge", fail)
    main.app.dependency_overrides[get_db] = override_db
    try:
        response = client.post("/api/v1/knowledge/search", json={"query": "flood guidance"})
    finally:
        main.app.dependency_overrides.clear()

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "RAG_RETRIEVAL_FAILED"
    assert "vector store internals" not in response.text
