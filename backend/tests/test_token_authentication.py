"""Exercise project authentication defaults with test-only protected routes."""

from datetime import timedelta

import pytest
from django.urls import path
from rest_framework import status
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import AccessToken

pytestmark = pytest.mark.django_db
PROTECTED_URL = "/test/protected"
ADMIN_URL = "/test/admin"


class ProtectedProbe(APIView):
    # Do not specify an authentication class: test the project's real defaults.
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"id": request.user.pk, "is_staff": request.user.is_staff})


class AdminProbe(APIView):
    permission_classes = [IsAdminUser]

    def get(self, request):
        return Response({"admin_access": True})


# These routes exist only while this test module runs, not in the application.
urlpatterns = [
    path("test/protected", ProtectedProbe.as_view()),
    path("test/admin", AdminProbe.as_view()),
]


@pytest.fixture(autouse=True)
def protected_test_routes(settings):
    settings.ROOT_URLCONF = __name__


@pytest.fixture
def access_token(customer):
    # Signed test data, not a mocked authentication result or force_authenticate.
    return AccessToken.for_user(customer)


def test_protected_api_denies_access_without_a_token(api_client):
    response = api_client.get(PROTECTED_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json().get("detail")


def test_protected_api_accepts_a_valid_token(api_client, customer, access_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    response = api_client.get(PROTECTED_URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"id": customer.pk, "is_staff": False}


@pytest.mark.parametrize("invalid_kind", ["malformed", "tampered-signature"])
def test_protected_api_denies_invalid_tokens(api_client, access_token, invalid_kind):
    token = "not-a-token"
    if invalid_kind == "tampered-signature":
        header, payload, signature = str(access_token).split(".")
        changed_signature = ("A" if signature[0] != "A" else "B") + signature[1:]
        token = f"{header}.{payload}.{changed_signature}"
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    response = api_client.get(PROTECTED_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json().get("detail")


def test_protected_api_denies_an_expired_token(api_client, access_token):
    # Produce a correctly signed token whose expiry is already in the past.
    access_token.set_exp(lifetime=timedelta(seconds=-1))
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    response = api_client.get(PROTECTED_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json().get("detail")


def test_customer_token_has_customer_access_but_no_admin_access(api_client, access_token):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_token}")

    customer_response = api_client.get(PROTECTED_URL)
    assert customer_response.status_code == status.HTTP_200_OK
    admin_response = api_client.get(ADMIN_URL)
    assert admin_response.status_code == status.HTTP_403_FORBIDDEN
    assert admin_response.json().get("detail")


def test_admin_token_can_access_admin_api(api_client, admin_user):
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(admin_user)}")

    response = api_client.get(ADMIN_URL)

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"admin_access": True}
