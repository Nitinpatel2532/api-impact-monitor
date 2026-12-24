import pytest
from django.contrib.auth import get_user_model


@pytest.mark.django_db
def test_health_endpoint(client):
    response = client.get("/api/health/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.django_db
def test_user_logs_in_with_email():
    user = get_user_model().objects.create_user("Dev@Example.com", "StrongPass123")
    assert user.email == "dev@example.com"
    assert user.check_password("StrongPass123")
