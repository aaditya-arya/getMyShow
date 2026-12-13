"""Registration requirements. These tests stay Red until the API is implemented."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

pytestmark = pytest.mark.django_db
REGISTER_URL = "/api/auth/register"


@pytest.fixture
def api_client():
    # No authentication: visitors must be able to create their first account.
    return APIClient()


@pytest.fixture
def registration_data():
    return {
        "full_name": "Avery Morgan",
        "email": "avery@example.com",
        "password": "StagePass!47Bright",
        "confirm_password": "StagePass!47Bright",
    }


def test_successful_registration_creates_a_normal_customer(api_client, registration_data):
    response = api_client.post(REGISTER_URL, registration_data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    assert get_user_model().objects.count() == 1
    user = get_user_model().objects.get(email=registration_data["email"])
    assert user.get_full_name() == registration_data["full_name"]
    assert user.is_active
    assert not user.is_staff
    assert not user.is_superuser
    assert response.json()["id"] == user.pk
    assert response.json()["full_name"] == registration_data["full_name"]
    assert response.json()["email"] == registration_data["email"]


@pytest.mark.parametrize(
    "duplicate_email",
    ["avery@example.com", "AVERY@EXAMPLE.COM"],
    ids=["same-email", "different-letter-case"],
)
def test_duplicate_email_is_rejected(api_client, registration_data, duplicate_email):
    first_response = api_client.post(REGISTER_URL, registration_data, format="json")
    assert first_response.status_code == status.HTTP_201_CREATED

    duplicate_data = {**registration_data, "full_name": "Another Customer", "email": duplicate_email}
    response = api_client.post(REGISTER_URL, duplicate_data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json().get("email"), "Return a clear error against the email field."
    assert get_user_model().objects.count() == 1
    user = get_user_model().objects.get(email=registration_data["email"])
    assert user.get_full_name() == registration_data["full_name"]


@pytest.mark.parametrize("missing_field", ["full_name", "email", "password", "confirm_password"])
def test_missing_registration_fields_are_rejected(api_client, registration_data, missing_field):
    del registration_data[missing_field]

    response = api_client.post(REGISTER_URL, registration_data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json().get(missing_field), "Explain which required field is missing."
    assert get_user_model().objects.count() == 0


@pytest.mark.parametrize(
    ("invalid_values", "error_field"),
    [
        pytest.param({"full_name": ""}, "full_name", id="empty-full-name"),
        pytest.param({"full_name": "   "}, "full_name", id="whitespace-full-name"),
        pytest.param({"email": ""}, "email", id="empty-email"),
        pytest.param({"email": "not-an-email"}, "email", id="invalid-email"),
        pytest.param({"password": ""}, "password", id="empty-password"),
        pytest.param({"confirm_password": ""}, "confirm_password", id="empty-confirmation"),
        pytest.param(
            {"password": "Ab!7", "confirm_password": "Ab!7"},
            "password",
            id="password-too-short",
        ),
        pytest.param(
            {"confirm_password": "DifferentPass!86"},
            "confirm_password",
            id="passwords-do-not-match",
        ),
    ],
)
def test_invalid_registration_details_are_rejected(
    api_client, registration_data, invalid_values, error_field
):
    registration_data.update(invalid_values)

    response = api_client.post(REGISTER_URL, registration_data, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json().get(error_field), "Return a clear error against the invalid field."
    assert get_user_model().objects.count() == 0


def test_registration_hashes_the_password_and_never_returns_it(api_client, registration_data):
    response = api_client.post(REGISTER_URL, registration_data, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    user = get_user_model().objects.get(email=registration_data["email"])
    assert user.password != registration_data["password"]
    assert user.has_usable_password()
    assert user.check_password(registration_data["password"])
    assert not user.check_password("AnIncorrectPass!92")

    body = response.json()
    assert "password" not in body
    assert "confirm_password" not in body
    assert registration_data["password"] not in response.content.decode()
    assert user.password not in response.content.decode()


def test_registration_cannot_grant_admin_privileges(api_client, registration_data):
    registration_data.update({"is_staff": True, "is_superuser": True, "role": "admin"})

    response = api_client.post(REGISTER_URL, registration_data, format="json")

    # Public registration ignores privilege fields supplied by a visitor.
    assert response.status_code == status.HTTP_201_CREATED
    assert get_user_model().objects.count() == 1
    user = get_user_model().objects.get(email=registration_data["email"])
    assert not user.is_staff
    assert not user.is_superuser
