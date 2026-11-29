from unittest import mock

import pytest
from django.db.utils import OperationalError
from django.urls import reverse


@pytest.mark.django_db
def test_home_page_opens(client):
    response = client.get(reverse("core:home"))
    assert response.status_code == 200
    assert "Tech Point" in response.content.decode()


@pytest.mark.django_db
def test_health_ok_when_database_available(client):
    response = client.get(reverse("core:health"))
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_reports_unavailable_database(client):
    with mock.patch(
        "apps.core.views.connection.ensure_connection",
        side_effect=OperationalError("connection refused"),
    ):
        response = client.get(reverse("core:health"))
    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "unavailable"}


def test_health_rejects_post(client):
    assert client.post(reverse("core:health")).status_code == 405
