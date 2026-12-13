"""Admin inventory must include past events without exposing them to customers."""

from datetime import timedelta

import pytest
from django.utils import timezone

from .test_bookings import booking_event, signed_client

pytestmark = pytest.mark.django_db


def test_staff_inventory_includes_past_events(admin_user, booking_event):
    booking_event.date_time = timezone.now() - timedelta(days=1)
    booking_event.save(update_fields=["date_time"])
    response = signed_client(admin_user).get("/api/events/manage")
    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [booking_event.pk]


def test_customer_cannot_read_admin_inventory(customer):
    assert signed_client(customer).get("/api/events/manage").status_code == 403


def test_anonymous_cannot_read_admin_inventory(api_client):
    assert api_client.get("/api/events/manage").status_code == 401
