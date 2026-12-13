"""Booking Red/Green contract, including real PostgreSQL concurrency."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier

import pytest
from django.apps import apps
from django.db import close_old_connections, connections
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from events.models import Event

pytestmark = pytest.mark.django_db


@pytest.fixture
def booking_event():
    return Event.objects.create(
        event_code="BOOK001", name="Purple Nights", venue="Ahmedabad", category="Concert",
        date_time=timezone.now() + timedelta(days=10), ticket_price="999.50", available_seats=5,
    )


def signed_client(user):
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(user)}")
    return client


def booking_model():
    return apps.get_model("bookings", "Booking")


def test_successful_booking_deducts_seats_and_stores_original_total(customer, booking_event):
    response = signed_client(customer).post(f"/api/events/{booking_event.pk}/book", {
        "tickets": 2, "total_price": "0.01", "user": 999999, "status": "cancelled",
    }, format="json")
    assert response.status_code == 201
    result = response.json()
    saved = booking_model().objects.get(pk=result["id"])
    assert saved.user_id == customer.pk
    assert saved.event_id == booking_event.pk
    assert saved.tickets == 2
    assert saved.total_price == Decimal("1999.00")
    assert saved.status == "confirmed"
    assert timezone.now() - saved.booked_at < timedelta(seconds=10)
    assert result["total_price"] == "1999.00"
    assert result["event"]["id"] == booking_event.pk
    assert result["status"] == "confirmed"
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 3


@pytest.mark.parametrize("body", [{}, {"tickets": 0}, {"tickets": -1}, {"tickets": 1.5},
                                     {"tickets": True}, {"tickets": "2"}, {"tickets": None}, {"tickets": 6}])
def test_invalid_booking_leaves_no_records_or_seat_changes(customer, booking_event, body):
    response = signed_client(customer).post(f"/api/events/{booking_event.pk}/book", body, format="json")
    assert response.status_code == 400
    assert "tickets" in response.json()
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 5
    assert not booking_model().objects.exists()


@pytest.mark.parametrize("state", ["past", "sold-out"])
def test_past_and_sold_out_events_rejected(customer, booking_event, state):
    if state == "past":
        booking_event.date_time = timezone.now() - timedelta(seconds=1)
    else:
        booking_event.available_seats = 0
    booking_event.save()
    response = signed_client(customer).post(f"/api/events/{booking_event.pk}/book", {"tickets": 1}, format="json")
    assert response.status_code == 400
    booking_event.refresh_from_db()
    assert booking_event.available_seats == (5 if state == "past" else 0)
    assert not booking_model().objects.exists()


def test_booking_last_seats_sells_out_event(customer, booking_event):
    response = signed_client(customer).post(f"/api/events/{booking_event.pk}/book", {"tickets": 5}, format="json")
    assert response.status_code == 201
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 0


def test_user_only_sees_own_bookings_and_price_stays_original(customer, admin_user, booking_event):
    client = signed_client(customer)
    first = client.post(f"/api/events/{booking_event.pk}/book", {"tickets": 2}, format="json")
    assert first.status_code == 201
    other = signed_client(admin_user).post(f"/api/events/{booking_event.pk}/book", {"tickets": 1}, format="json")
    assert other.status_code == 201
    booking_event.ticket_price = "1500.00"
    booking_event.save()
    response = client.get("/api/bookings/me")
    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [first.json()["id"]]
    assert response.json()[0]["total_price"] == "1999.00"


def test_no_bookings_returns_empty_list(customer):
    response = signed_client(customer).get("/api/bookings/me")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("operation", ["book", "list"])
def test_anonymous_booking_apis_denied(api_client, booking_event, operation):
    response = api_client.get("/api/bookings/me") if operation == "list" else api_client.post(
        f"/api/events/{booking_event.pk}/book", {"tickets": 1}, format="json")
    assert response.status_code == 401


def test_unknown_event_returns_404(customer):
    response = signed_client(customer).post("/api/events/999999/book", {"tickets": 1}, format="json")
    assert response.status_code == 404
    assert not booking_model().objects.exists()


def test_event_with_booking_cannot_be_deleted(customer, admin_user, booking_event):
    response = signed_client(customer).post(f"/api/events/{booking_event.pk}/book", {"tickets": 1}, format="json")
    assert response.status_code == 201
    response = signed_client(admin_user).delete(f"/api/events/{booking_event.pk}")
    assert response.status_code == 409
    assert Event.objects.filter(pk=booking_event.pk).exists()
    assert booking_model().objects.count() == 1


def test_booking_write_failure_rolls_back_seat_deduction(customer, booking_event, monkeypatch):
    Booking = booking_model()
    def fail_write(*args, **kwargs):
        raise RuntimeError("simulated booking insert failure")
    monkeypatch.setattr(Booking.objects, "create", fail_write)
    with pytest.raises(RuntimeError, match="simulated booking insert failure"):
        signed_client(customer).post(f"/api/events/{booking_event.pk}/book", {"tickets": 2}, format="json")
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 5
    assert not Booking.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_simultaneous_bookings_cannot_oversell(customer, booking_event):
    token = str(AccessToken.for_user(customer))
    barrier = Barrier(2)
    def book():
        close_old_connections()
        try:
            client = APIClient()
            client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
            barrier.wait(timeout=10)
            return client.post(f"/api/events/{booking_event.pk}/book", {"tickets": 4}, format="json").status_code
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as workers:
        results = list(workers.map(lambda _: book(), range(2)))
    assert sorted(results) == [201, 400]
    booking_event.refresh_from_db()
    assert booking_event.available_seats == 1
    assert booking_model().objects.count() == 1
    assert booking_model().objects.get().tickets == 4
