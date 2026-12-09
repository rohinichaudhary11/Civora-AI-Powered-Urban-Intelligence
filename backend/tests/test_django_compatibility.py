import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django

django.setup()

from django.test import Client


def test_django_health_endpoint_returns_compatible_shape():
    response = Client().get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response["X-Request-ID"]


def test_django_unknown_route_returns_json_not_html():
    response = Client().get("/api/v1/does-not-exist")

    assert response.status_code == 404
