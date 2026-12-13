"""Expected email/password login behaviour, before login is implemented."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework_simplejwt.tokens import AccessToken

pytestmark = pytest.mark.django_db
LOGIN_URL = "/api/auth/login"
INVALID_CREDENTIALS = {"detail": "Invalid email or password."}


def test_registered_customer_can_log_in_with_email_and_password(api_client, credentials):
    registration = api_client.post(
        "/api/auth/register",
        {"full_name": "Avery Morgan", **credentials, "confirm_password": credentials["password"]},
        format="json",
    )
    assert registration.status_code == status.HTTP_201_CREATED
    user = get_user_model().objects.get(email=credentials["email"])

    response = api_client.post(LOGIN_URL, credentials, format="json")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert isinstance(body["access"], str) and body["access"]
    # Validate the signature/expiry rather than only checking that a string exists.
    token = AccessToken(body["access"])
    assert str(token["user_id"]) == str(user.pk)
    assert token["token_type"] == "access"
    assert body["user"]["id"] == user.pk
    assert body["user"]["full_name"] == user.get_full_name()
    assert body["user"]["email"] == user.email
    assert body["user"]["role"] == "customer"
    assert "password" not in body["user"]
    assert credentials["password"] not in response.content.decode()
    assert user.password not in response.content.decode()


def test_login_email_is_case_insensitive(api_client, customer, credentials):
    response = api_client.post(
        LOGIN_URL, {**credentials, "email": customer.email.upper()}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["user"]["id"] == customer.pk


def test_incorrect_password_is_rejected(api_client, customer, credentials):
    response = api_client.post(
        LOGIN_URL, {**credentials, "password": "IncorrectPass!73"}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == INVALID_CREDENTIALS
    assert get_user_model().objects.count() == 1


def test_unregistered_email_is_rejected(api_client, credentials):
    response = api_client.post(
        LOGIN_URL, {**credentials, "email": "unknown@example.com"}, format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == INVALID_CREDENTIALS
    assert get_user_model().objects.count() == 0


@pytest.mark.parametrize(
    ("payload", "error_fields"),
    [
        pytest.param({}, ["email", "password"], id="missing-both"),
        pytest.param({"password": "StagePass!47Bright"}, ["email"], id="missing-email"),
        pytest.param({"email": "avery@example.com"}, ["password"], id="missing-password"),
        pytest.param(
            {"email": "", "password": "StagePass!47Bright"}, ["email"], id="empty-email"
        ),
        pytest.param(
            {"email": "avery@example.com", "password": ""}, ["password"], id="empty-password"
        ),
        pytest.param({"email": "", "password": ""}, ["email", "password"], id="empty-both"),
        pytest.param(
            {"email": "   ", "password": "StagePass!47Bright"},
            ["email"],
            id="whitespace-email",
        ),
    ],
)
def test_missing_or_empty_credentials_return_validation_errors(api_client, payload, error_fields):
    response = api_client.post(LOGIN_URL, payload, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    for field in error_fields:
        assert response.json().get(field), f"Explain that {field} is required."
    assert "access" not in response.json()
    assert get_user_model().objects.count() == 0


def test_inactive_customer_cannot_log_in(api_client, customer, credentials):
    customer.is_active = False
    customer.save(update_fields=["is_active"])

    response = api_client.post(LOGIN_URL, credentials, format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == INVALID_CREDENTIALS


def test_admin_can_log_in_with_admin_role(api_client, admin_user, credentials):
    response = api_client.post(
        LOGIN_URL, {"email": admin_user.email, "password": credentials["password"]}, format="json"
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    token = AccessToken(body["access"])
    assert str(token["user_id"]) == str(admin_user.pk)
    assert body["user"]["id"] == admin_user.pk
    assert body["user"]["role"] == "admin"
    assert not admin_user.is_superuser
