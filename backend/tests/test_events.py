"""Event management contract: real JWT requests and PostgreSQL persistence."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.apps import apps
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_client(admin_user):
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(admin_user)}")
    return client


@pytest.fixture
def customer_client(customer):
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(customer)}")
    return client


@pytest.fixture
def event_payload():
    return {
        "event_code": "GMS001",
        "name": "Ahmedabad Music Festival",
        "venue": "Ahmedabad",
        "category": "Concert",
        "date_time": (timezone.now() + timedelta(days=12)).isoformat(),
        "ticket_price": "999.00",
        "available_seats": 100,
    }


def create_event(client, payload, **changes):
    response = client.post("/api/events", {**payload, **changes}, format="json")
    assert response.status_code == 201, response.data if hasattr(response, "data") else response.status_code
    return response.json()


def event_model():
    return apps.get_model("events", "Event")


def test_admin_creates_event_saved_with_generated_id(admin_client, event_payload):
    result = create_event(admin_client, event_payload, id=987654)
    assert isinstance(result["id"], int)
    assert result["id"] != 987654
    saved = event_model().objects.get(pk=result["id"])
    for field in ("event_code", "name", "venue", "category", "available_seats"):
        assert getattr(saved, field) == event_payload[field]
        assert result[field] == event_payload[field]
    assert saved.ticket_price == Decimal("999.00")
    assert result["ticket_price"] == "999.00"
    assert saved.date_time.isoformat() == event_payload["date_time"]


def test_customer_cannot_create_event(customer_client, event_payload):
    response = customer_client.post("/api/events", event_payload, format="json")
    assert response.status_code == 403
    assert not event_model().objects.exists()


def test_duplicate_event_code_rejected_without_extra_row(admin_client, event_payload):
    first = create_event(admin_client, event_payload)
    response = admin_client.post("/api/events", event_payload, format="json")
    assert response.status_code == 400
    assert "event_code" in response.json()
    assert list(event_model().objects.values_list("pk", flat=True)) == [first["id"]]


@pytest.mark.parametrize("field", ["event_code", "name", "venue", "category", "date_time", "ticket_price", "available_seats"])
def test_creation_requires_each_event_field(admin_client, event_payload, field):
    del event_payload[field]
    response = admin_client.post("/api/events", event_payload, format="json")
    assert response.status_code == 400
    assert field in response.json()
    assert not event_model().objects.exists()


@pytest.mark.parametrize(("field", "value"), [
    ("event_code", " "), ("name", " "), ("venue", ""), ("category", ""),
    ("date_time", "not-a-date"), ("ticket_price", "-0.01"),
    ("ticket_price", "12.345"), ("ticket_price", "NaN"),
    ("available_seats", -1), ("available_seats", 1.5),
    ("available_seats", True), ("available_seats", None),
])
def test_invalid_event_details_rejected(admin_client, event_payload, field, value):
    response = admin_client.post("/api/events", {**event_payload, field: value}, format="json")
    assert response.status_code == 400
    assert field in response.json()
    assert not event_model().objects.exists()


def test_free_sold_out_event_is_valid(admin_client, event_payload):
    result = create_event(admin_client, event_payload, ticket_price="0.00", available_seats=0)
    assert result["ticket_price"] == "0.00"
    assert result["available_seats"] == 0


def test_admin_updates_event_and_retains_id(admin_client, event_payload):
    event = create_event(admin_client, event_payload)
    updated = {**event_payload, "name": "Updated Festival", "venue": "Surat", "category": "Theatre",
               "ticket_price": "1200.50", "available_seats": 120, "event_code": "GMS002",
               "date_time": (timezone.now() + timedelta(days=20)).isoformat()}
    response = admin_client.put(f"/api/events/{event['id']}", updated, format="json")
    assert response.status_code == 200
    assert response.json()["id"] == event["id"]
    saved = event_model().objects.get(pk=event["id"])
    for field in ("event_code", "name", "venue", "category", "available_seats"):
        assert getattr(saved, field) == updated[field]
    assert saved.ticket_price == Decimal("1200.50")
    assert saved.date_time.isoformat() == updated["date_time"]


def test_admin_can_update_without_changing_own_code(admin_client, event_payload):
    event = create_event(admin_client, event_payload)
    response = admin_client.put(f"/api/events/{event['id']}", {**event_payload, "name": "New Name"}, format="json")
    assert response.status_code == 200
    assert event_model().objects.get(pk=event["id"]).name == "New Name"


def test_update_to_existing_code_is_rejected_atomically(admin_client, event_payload):
    first = create_event(admin_client, event_payload)
    second = create_event(admin_client, event_payload, event_code="GMS002")
    response = admin_client.put(f"/api/events/{second['id']}", {**event_payload, "name": "Should not save"}, format="json")
    assert response.status_code == 400
    assert "event_code" in response.json()
    assert event_model().objects.get(pk=second["id"]).event_code == "GMS002"
    assert event_model().objects.get(pk=second["id"]).name == event_payload["name"]
    assert event_model().objects.get(pk=first["id"]).event_code == "GMS001"


@pytest.mark.parametrize(("field", "value"), [("ticket_price", "-1.00"), ("available_seats", -1), ("available_seats", 2.5)])
def test_invalid_update_preserves_original_event(admin_client, event_payload, field, value):
    event = create_event(admin_client, event_payload)
    response = admin_client.put(f"/api/events/{event['id']}", {**event_payload, field: value, "name": "Invalid update"}, format="json")
    assert response.status_code == 400
    assert field in response.json()
    saved = event_model().objects.get(pk=event["id"])
    assert saved.name == event_payload["name"]
    assert saved.ticket_price == Decimal("999.00")
    assert saved.available_seats == 100


def test_admin_adds_seats(admin_client, event_payload):
    event = create_event(admin_client, event_payload)
    response = admin_client.post(f"/api/events/{event['id']}/add-seats", {"seats": 50}, format="json")
    assert response.status_code == 200
    assert response.json()["available_seats"] == 150
    assert event_model().objects.get(pk=event["id"]).available_seats == 150


@pytest.mark.parametrize("body", [{"seats": -1}, {"seats": 0}, {"seats": 1.5}, {"seats": True}, {"seats": None}, {}, {"seats": "abc"}, {"seats": 2147483647}])
def test_invalid_seat_addition_preserves_seats(admin_client, event_payload, body):
    event = create_event(admin_client, event_payload)
    response = admin_client.post(f"/api/events/{event['id']}/add-seats", body, format="json")
    assert response.status_code == 400
    assert "seats" in response.json()
    assert event_model().objects.get(pk=event["id"]).available_seats == 100


@pytest.mark.parametrize("operation", ["update", "delete", "add-seats"])
def test_customer_cannot_modify_events(admin_client, customer_client, event_payload, operation):
    event = create_event(admin_client, event_payload)
    url = f"/api/events/{event['id']}"
    if operation == "update":
        response = customer_client.put(url, {**event_payload, "name": "Changed"}, format="json")
    elif operation == "delete":
        response = customer_client.delete(url)
    else:
        response = customer_client.post(f"{url}/add-seats", {"seats": 50}, format="json")
    assert response.status_code == 403
    saved = event_model().objects.get(pk=event["id"])
    assert saved.name == event_payload["name"]
    assert saved.available_seats == 100


@pytest.mark.parametrize(("method", "url", "body"), [
    ("get", "/api/events", None), ("get", "/api/events/search", None),
    ("post", "/api/events", {}), ("put", "/api/events/1", {}),
    ("delete", "/api/events/1", None), ("post", "/api/events/1/add-seats", {"seats": 50}),
])
def test_anonymous_event_access_denied(api_client, method, url, body):
    response = getattr(api_client, method)(url, body, format="json")
    assert response.status_code == 401


def test_admin_deletes_event_without_bookings(admin_client, event_payload):
    event = create_event(admin_client, event_payload)
    response = admin_client.delete(f"/api/events/{event['id']}")
    assert response.status_code == 204
    assert not event_model().objects.filter(pk=event["id"]).exists()


@pytest.mark.parametrize("operation", ["update", "delete", "add-seats"])
def test_missing_event_returns_404(admin_client, event_payload, operation):
    if operation == "update":
        response = admin_client.put("/api/events/999999", event_payload, format="json")
    elif operation == "delete":
        response = admin_client.delete("/api/events/999999")
    else:
        response = admin_client.post("/api/events/999999/add-seats", {"seats": 50}, format="json")
    assert response.status_code == 404
    assert not event_model().objects.exists()


@pytest.mark.parametrize("url", ["/api/events", "/api/events/search"])
def test_upcoming_results_exclude_past_events_and_sort_by_start(admin_client, customer_client, event_payload, url):
    create_event(admin_client, event_payload, event_code="PAST", date_time=(timezone.now() - timedelta(days=1)).isoformat())
    later = create_event(admin_client, event_payload, event_code="LATER")
    earlier = create_event(admin_client, event_payload, event_code="EARLIER", date_time=(timezone.now() + timedelta(days=2)).isoformat())
    response = customer_client.get(url)
    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [earlier["id"], later["id"]]


@pytest.mark.parametrize("url", ["/api/events", "/api/events/search"])
def test_empty_upcoming_list(customer_client, url):
    response = customer_client.get(url)
    assert response.status_code == 200
    assert response.json() == []


def seed_search_events(admin_client, payload):
    day = timezone.localdate() + timedelta(days=30)
    # 00:15 local time is the previous UTC day: date filtering must use local dates.
    start = timezone.datetime.combine(day, timezone.datetime.min.time(), tzinfo=timezone.get_current_timezone()) + timedelta(minutes=15)
    target = create_event(admin_client, payload, date_time=start.isoformat(), ticket_price="999.00")
    create_event(admin_client, payload, event_code="OTHER", name="City Tech Summit", venue="Mumbai", category="Conference", date_time=(start + timedelta(days=1)).isoformat(), ticket_price="1500.00")
    create_event(admin_client, payload, event_code="LATE", date_time=(start + timedelta(days=2)).isoformat(), ticket_price="2000.00")
    create_event(admin_client, payload, event_code="PAST", date_time=(timezone.now() - timedelta(days=1)).isoformat())
    return target, day


@pytest.mark.parametrize(("filters", "expected_codes"), [
    ({"name": "mUsIc"}, {"GMS001", "LATE"}),
    ({"venue": "aHMed"}, {"GMS001", "LATE"}),
    ({"category": "cOnCeRt"}, {"GMS001", "LATE"}),
    ({"category": "con"}, set()),
    ({"name": "no such event"}, set()),
    ({"min_price": "999.00", "max_price": "999.00"}, {"GMS001"}),
    ({"min_price": "1500.00"}, {"OTHER", "LATE"}),
    ({"max_price": "1500.00"}, {"GMS001", "OTHER"}),
    ({"venue": "Ahmedabad", "max_price": "1000"}, {"GMS001"}),
    ({"name": "Music", "venue": "Mumbai"}, set()),
])
def test_search_filters(admin_client, customer_client, event_payload, filters, expected_codes):
    seed_search_events(admin_client, event_payload)
    response = customer_client.get("/api/events/search", filters)
    assert response.status_code == 200
    assert {event["event_code"] for event in response.json()} == expected_codes


def test_combined_filters_include_date_and_price_boundaries(admin_client, customer_client, event_payload):
    target, day = seed_search_events(admin_client, event_payload)
    response = customer_client.get("/api/events/search", {
        "name": "music", "venue": "ahmedabad", "category": "concert",
        "date_from": day.isoformat(), "date_to": day.isoformat(),
        "min_price": "999", "max_price": "999",
    })
    assert response.status_code == 200
    assert [event["id"] for event in response.json()] == [target["id"]]


@pytest.mark.parametrize("bound", ["date_from", "date_to"])
def test_one_sided_date_filter(admin_client, customer_client, event_payload, bound):
    _, day = seed_search_events(admin_client, event_payload)
    response = customer_client.get("/api/events/search", {bound: (day + timedelta(days=1)).isoformat()})
    assert response.status_code == 200
    expected = {"OTHER", "LATE"} if bound == "date_from" else {"GMS001", "OTHER"}
    assert {event["event_code"] for event in response.json()} == expected


@pytest.mark.parametrize(("filters", "error_field"), [
    ({"date_from": "bad-date"}, "date_from"), ({"date_to": "2026-99-99"}, "date_to"),
    ({"min_price": "cheap"}, "min_price"), ({"max_price": "NaN"}, "max_price"),
    ({"min_price": "-1"}, "min_price"), ({"max_price": "-1"}, "max_price"),
    ({"min_price": "100", "max_price": "10"}, "max_price"),
    ({"date_from": "2027-02-01", "date_to": "2027-01-01"}, "date_to"),
])
def test_invalid_search_filters_return_validation_errors(customer_client, filters, error_field):
    response = customer_client.get("/api/events/search", filters)
    assert response.status_code == 400
    assert error_field in response.json()
