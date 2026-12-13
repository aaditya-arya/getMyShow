"""Cancellation contract written after booking Green, before cancellation code."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from django.db import close_old_connections, connections
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from .test_bookings import booking_event, booking_model, signed_client

pytestmark = pytest.mark.django_db


def reserve(customer, event):
    response = signed_client(customer).post(f"/api/events/{event.pk}/book", {"tickets": 2}, format="json")
    assert response.status_code == 201
    return response.json()


def test_cancellation_restores_seats_retains_record_and_original_price(customer, booking_event):
    booking = reserve(customer, booking_event)
    response = signed_client(customer).post(f"/api/bookings/{booking['id']}/cancel")
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 5
    saved = booking_model().objects.get(pk=booking["id"])
    assert saved.status == "cancelled"
    assert str(saved.total_price) == "1999.00"
    assert saved.tickets == 2
    listed = signed_client(customer).get("/api/bookings/me").json()
    assert listed[0]["status"] == "cancelled"


def test_cannot_cancel_twice(customer, booking_event):
    booking = reserve(customer, booking_event)
    client = signed_client(customer)
    assert client.post(f"/api/bookings/{booking['id']}/cancel").status_code == 200
    assert client.post(f"/api/bookings/{booking['id']}/cancel").status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 5


def test_even_admin_cannot_cancel_another_users_booking(customer, admin_user, booking_event):
    booking = reserve(customer, booking_event)
    response = signed_client(admin_user).post(f"/api/bookings/{booking['id']}/cancel")
    assert response.status_code == 404
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 3
    assert booking_model().objects.get(pk=booking["id"]).status == "confirmed"


def test_cannot_cancel_after_event_start(customer, booking_event):
    booking = reserve(customer, booking_event)
    booking_event.date_time = timezone.now() - timedelta(seconds=1)
    booking_event.save(update_fields=["date_time"])
    response = signed_client(customer).post(f"/api/bookings/{booking['id']}/cancel")
    assert response.status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 3
    assert booking_model().objects.get(pk=booking["id"]).status == "confirmed"


def test_anonymous_cancellation_denied(api_client):
    assert api_client.post("/api/bookings/1/cancel").status_code == 401


def test_missing_booking_returns_404(customer):
    assert signed_client(customer).post("/api/bookings/999999/cancel").status_code == 404


def test_cancel_write_failure_rolls_back_restored_seats(customer, booking_event, monkeypatch):
    booking = reserve(customer, booking_event)
    def fail_write(*args, **kwargs):
        raise RuntimeError("simulated cancellation write failure")
    monkeypatch.setattr(booking_model(), "save", fail_write)
    with pytest.raises(RuntimeError, match="simulated cancellation write failure"):
        signed_client(customer).post(f"/api/bookings/{booking['id']}/cancel")
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 3
    assert booking_model().objects.get(pk=booking["id"]).status == "confirmed"


def test_cancel_overflow_rejected_without_partial_change(customer, booking_event):
    booking = reserve(customer, booking_event)
    booking_event.available_seats = 2147483647
    booking_event.save()
    assert signed_client(customer).post(f"/api/bookings/{booking['id']}/cancel").status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 2147483647
    assert booking_model().objects.get(pk=booking["id"]).status == "confirmed"


@pytest.mark.django_db(transaction=True)
def test_simultaneous_cancellations_restore_seats_once(customer, booking_event):
    booking = reserve(customer, booking_event)
    token = str(AccessToken.for_user(customer))
    barrier = Barrier(2)
    def cancel():
        close_old_connections()
        try:
            client = APIClient()
            client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
            barrier.wait(timeout=10)
            return client.post(f"/api/bookings/{booking['id']}/cancel").status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: cancel(), range(2)))
    assert sorted(results) == [200, 400]
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 5
    assert booking_model().objects.get(pk=booking["id"]).status == "cancelled"
