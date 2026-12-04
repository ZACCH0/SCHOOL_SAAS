"""T18: /health/ is the probe Render and uptime monitors call.

It must answer without a session (a monitor cannot log in), must not report
"ok" while the database is unreachable, and must never leak the real reason
for a failure to an anonymous caller.
"""

import pytest
from django.urls import reverse

HEALTH_URL = "/health/"


class _BrokenConnection:
    """Stands in for django.db.connection when the database is down."""

    def cursor(self):
        raise RuntimeError(
            "could not connect to server: Connection refused "
            "(host=ep-quiet-king-pooler.neon.tech user=neondb_owner)"
        )


def test_url_is_health_slash():
    assert reverse("core:health") == HEALTH_URL


@pytest.mark.django_db
def test_anonymous_caller_gets_ok(client):
    response = client.get(HEALTH_URL)

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


@pytest.mark.django_db
def test_head_is_allowed_for_monitors(client):
    assert client.head(HEALTH_URL).status_code == 200


@pytest.mark.django_db
def test_post_is_refused(client):
    assert client.post(HEALTH_URL).status_code == 405


@pytest.mark.django_db
def test_response_is_never_cached(client):
    response = client.get(HEALTH_URL)

    cache_control = response["Cache-Control"]
    assert "no-store" in cache_control
    assert "no-cache" in cache_control


@pytest.mark.django_db
def test_response_is_json_not_a_page(client):
    response = client.get(HEALTH_URL)

    assert response["Content-Type"] == "application/json"
    assert b"<html" not in response.content.lower()


@pytest.mark.django_db
def test_database_failure_returns_503(client, monkeypatch):
    monkeypatch.setattr("apps.core.views.connection", _BrokenConnection())

    response = client.get(HEALTH_URL)

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "error"}


@pytest.mark.django_db
def test_database_failure_does_not_leak_the_reason(client, monkeypatch):
    monkeypatch.setattr("apps.core.views.connection", _BrokenConnection())

    body = client.get(HEALTH_URL).content.decode()

    for secret in ("Connection refused", "neon.tech", "neondb_owner", "host="):
        assert secret not in body


@pytest.mark.django_db
def test_database_failure_is_logged_for_the_operator(client, monkeypatch, caplog):
    monkeypatch.setattr("apps.core.views.connection", _BrokenConnection())

    with caplog.at_level("ERROR", logger="apps.core.views"):
        client.get(HEALTH_URL)

    assert "database is unreachable" in caplog.text
