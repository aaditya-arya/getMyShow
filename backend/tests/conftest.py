"""Shared API clients and users for authentication tests."""

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def credentials():
    return {"email": "avery@example.com", "password": "StagePass!47Bright"}


@pytest.fixture
def customer(credentials):
    return get_user_model().objects.create_user(
        username="internal-customer-id",
        first_name="Avery Morgan",
        email=credentials["email"],
        password=credentials["password"],
    )


@pytest.fixture
def admin_user(credentials):
    # Admin permission uses Django's staff flag; superuser access is not required.
    return get_user_model().objects.create_user(
        username="internal-admin-id",
        first_name="Casey Admin",
        email="admin@example.com",
        password=credentials["password"],
        is_staff=True,
    )
