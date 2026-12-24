import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

REGISTER_URL = "/api/auth/register/"
LOGIN_URL = "/api/auth/login/"
REFRESH_URL = "/api/auth/refresh/"

EMAIL = "dev@example.com"
PASSWORD = "StrongPass123"

pytestmark = pytest.mark.django_db


@pytest.fixture
def api():
    return APIClient()


@pytest.fixture
def user():
    return get_user_model().objects.create_user(EMAIL, PASSWORD)


def test_register_creates_user_with_hashed_password(api):
    response = api.post(REGISTER_URL, {"email": "Dev@Example.com", "password": PASSWORD})

    assert response.status_code == 201
    assert response.json()["email"] == EMAIL
    assert "password" not in response.json()

    saved_user = get_user_model().objects.get(email=EMAIL)
    assert saved_user.password != PASSWORD
    assert saved_user.check_password(PASSWORD)


def test_register_rejects_duplicate_email_in_any_case(api, user):
    response = api.post(REGISTER_URL, {"email": "DEV@example.com", "password": PASSWORD})

    assert response.status_code == 400
    assert "email" in response.json()
    assert get_user_model().objects.count() == 1


@pytest.mark.parametrize("password", ["short1", "password123", "8264019375", EMAIL])
def test_register_rejects_weak_password(api, password):
    response = api.post(REGISTER_URL, {"email": EMAIL, "password": password})

    assert response.status_code == 400
    assert "password" in response.json()
    assert not get_user_model().objects.exists()


@pytest.mark.parametrize(
    "data, field",
    [
        ({"password": PASSWORD}, "email"),
        ({"email": EMAIL}, "password"),
        ({"email": "not-an-email", "password": PASSWORD}, "email"),
    ],
)
def test_register_rejects_missing_or_invalid_fields(api, data, field):
    response = api.post(REGISTER_URL, data)

    assert response.status_code == 400
    assert field in response.json()


def test_register_cannot_create_admin(api):
    data = {"email": EMAIL, "password": PASSWORD, "is_staff": True, "is_superuser": True}
    response = api.post(REGISTER_URL, data)

    assert response.status_code == 201
    saved_user = get_user_model().objects.get(email=EMAIL)
    assert not saved_user.is_staff
    assert not saved_user.is_superuser


@pytest.mark.parametrize("email", [EMAIL, "Dev@Example.com"])
def test_login_returns_tokens_for_the_user(api, user, email):
    response = api.post(LOGIN_URL, {"email": email, "password": PASSWORD})

    assert response.status_code == 200
    assert "refresh" in response.json()
    token = AccessToken(response.json()["access"])
    assert str(token["user_id"]) == str(user.id)


@pytest.mark.parametrize(
    "email, password",
    [(EMAIL, "WrongPass123"), ("nobody@example.com", PASSWORD)],
)
def test_login_rejects_wrong_details(api, user, email, password):
    response = api.post(LOGIN_URL, {"email": email, "password": password})

    assert response.status_code == 401
    assert "access" not in response.json()


def test_refresh_returns_new_access_token(api, user):
    tokens = api.post(LOGIN_URL, {"email": EMAIL, "password": PASSWORD}).json()
    response = api.post(REFRESH_URL, {"refresh": tokens["refresh"]})

    assert response.status_code == 200
    token = AccessToken(response.json()["access"])
    assert str(token["user_id"]) == str(user.id)


def test_refresh_rejects_invalid_token(api):
    response = api.post(REFRESH_URL, {"refresh": "not-a-token"})

    assert response.status_code == 401
