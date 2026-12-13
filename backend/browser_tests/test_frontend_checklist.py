"""Submission checklist against real APIs; no substituted event/booking data."""

from datetime import timedelta
import os

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from events.models import Event
from .test_application import frontend_url

pytestmark = pytest.mark.django_db(transaction=True)


def user_and_events():
    User = get_user_model()
    customer = User.objects.create_user(username="check-customer", email="customer.check@example.com", password="StagePass!47Bright", first_name="Avery Morgan")
    other = User.objects.create_user(username="check-other", email="other.check@example.com", password="StagePass!47Bright")
    admin = User.objects.create_user(username="check-admin", email="admin.check@example.com", password="StagePass!47Bright", is_staff=True)
    day = timezone.localdate() + timedelta(days=14)
    start = timezone.make_aware(timezone.datetime.combine(day, timezone.datetime.min.time())) + timedelta(hours=19)
    common = dict(venue="Riverfront Ahmedabad", category="Concert", date_time=start, ticket_price="999.00", available_seats=6)
    target = Event.objects.create(event_code="CHECK001", name="Ahmedabad Music Festival", **common)
    Event.objects.create(event_code="CHECK002", name="Ideas After Hours", **{**common, "venue": "Mumbai", "category": "Conference", "date_time": start + timedelta(days=1), "ticket_price": "499.00"})
    Event.objects.create(event_code="CHECK003", name="Midnight Jazz", **{**common, "venue": "Vadodara", "ticket_price": "799.00", "available_seats": 0, "date_time": start + timedelta(days=2)})
    Event.objects.create(event_code="CHECKPAST", name="Past Showcase", **{**common, "date_time": timezone.now() - timedelta(days=1)})
    return customer, other, admin, target, day


def browser_context(playwright):
    channel = os.getenv("GETMYSHOW_BROWSER_CHANNEL", "msedge" if os.name == "nt" else "chromium")
    browser = playwright.chromium.launch(headless=True, **({} if channel == "chromium" else {"channel": channel}))
    return browser, browser.new_context(viewport={"width": 1440, "height": 1000}, timezone_id="Asia/Kolkata", reduced_motion="reduce")


def login(page, url, email):
    page.goto(url)
    page.get_by_role("button", name="Sign in", exact=True).click()
    page.get_by_label("Email", exact=True).fill(email)
    page.get_by_label("Password", exact=True).fill("StagePass!47Bright")
    page.get_by_role("button", name="Sign in", exact=True).click()
    expect(page.get_by_role("heading", name="Upcoming events", exact=True)).to_be_visible()


def test_real_filters_inventory_history_and_customer_isolation(frontend_url):
    customer, other, admin, target, day = user_and_events()
    other_token, admin_token = str(AccessToken.for_user(other)), str(AccessToken.for_user(admin))
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {other_token}")
    first_other = client.post(f"/api/events/{target.pk}/book", {"tickets": 1}, format="json")
    assert first_other.status_code == 201
    with sync_playwright() as p:
        browser, context = browser_context(p)
        page = context.new_page()
        login(page, frontend_url, customer.email)
        expect(page.get_by_role("heading", name="Ahmedabad Music Festival", exact=True)).to_be_visible()
        expect(page.get_by_role("heading", name="Past Showcase", exact=True)).to_have_count(0)
        expect(page.get_by_role("button", name="Manage events", exact=True)).to_have_count(0)
        target_card = page.locator("article").filter(has=page.get_by_role("heading", name=target.name, exact=True))
        for text in ("CHECK001", "Riverfront Ahmedabad", "Concert", "₹999.00", "5 seats left"):
            expect(target_card.get_by_text(text, exact=True)).to_be_visible()

        cases = [
            ({"Event name": "music"}, target.name),
            ({"Venue": "riverfront"}, target.name),
            ({"Category": "conference"}, "Ideas After Hours"),
            ({"From date": day.isoformat(), "To date": day.isoformat()}, target.name),
            ({"Minimum price": "998", "Maximum price": "1000"}, target.name),
            ({"Event name": "music", "Venue": "ahmedabad", "Category": "concert", "From date": day.isoformat(), "To date": day.isoformat(), "Minimum price": "999", "Maximum price": "999"}, target.name),
        ]
        for fields, match in cases:
            for label, value in fields.items():
                page.get_by_label(label, exact=True).fill(value)
            page.get_by_role("button", name="Search events", exact=True).click()
            expect(page.get_by_role("heading", name=match, exact=True)).to_be_visible()
            expect(page.locator(".event-card")).to_have_count(1)
            page.get_by_role("button", name="Clear filters", exact=True).click()
            expect(page.locator(".event-card")).to_have_count(3)
        page.get_by_label("Event name", exact=True).fill("no matching show")
        page.get_by_role("button", name="Search events", exact=True).click()
        expect(page.get_by_role("heading", name="No events found.", exact=True)).to_be_visible()
        page.get_by_role("button", name="Clear filters", exact=True).click()
        expect(page.locator(".event-card")).to_have_count(3)
        page.get_by_label("Minimum price", exact=True).fill("1000")
        page.get_by_label("Maximum price", exact=True).fill("10")
        page.get_by_role("button", name="Search events", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("greater than or equal")
        page.get_by_role("button", name="Clear filters", exact=True).click()
        expect(page.locator(".event-card")).to_have_count(3)

        page.get_by_role("button", name=f"Book {target.name}", exact=True).click()
        page.get_by_role("dialog").get_by_label("Tickets").fill("2")
        expect(page.get_by_role("dialog").get_by_text("₹1,998.00", exact=True)).to_be_visible()
        # Another genuine HTTP booking consumes the remaining seats while the
        # confirmation is open. No fetch interception or mocked business data.
        response = context.request.post(f"{frontend_url}/api/events/{target.pk}/book", data={"tickets": 5}, headers={"Authorization": f"Bearer {other_token}"})
        assert response.status == 201
        page.get_by_role("dialog").get_by_role("button", name="Confirm booking", exact=True).click()
        expect(page.get_by_role("dialog").get_by_role("alert")).to_contain_text("Not enough seats")
        page.get_by_role("button", name="Close dialog", exact=True).click()
        assert context.request.post(f"{frontend_url}/api/events/{target.pk}/add-seats", data={"seats": 5}, headers={"Authorization": f"Bearer {admin_token}"}).status == 200
        page.get_by_role("button", name="Clear filters", exact=True).click()
        expect(target_card.get_by_text("5 seats left", exact=True)).to_be_visible()
        page.get_by_role("button", name=f"Book {target.name}", exact=True).click()
        page.get_by_role("dialog").get_by_label("Tickets").fill("2")
        page.get_by_role("dialog").get_by_role("button", name="Confirm booking", exact=True).click()
        expect(target_card.get_by_text("3 seats left", exact=True)).to_be_visible()
        inventory = context.request.get(f"{frontend_url}/api/events/manage", headers={"Authorization": f"Bearer {admin_token}"}).json()
        changed = next(event for event in inventory if event["id"] == target.pk)
        changed["ticket_price"] = "1200.00"
        assert context.request.put(f"{frontend_url}/api/events/{target.pk}", data=changed, headers={"Authorization": f"Bearer {admin_token}"}).status == 200
        page.get_by_role("button", name="My bookings", exact=True).click()
        expect(page.locator(".booking-card")).to_have_count(1)
        expect(page.get_by_text("₹1,998.00", exact=True)).to_be_visible()
        expect(page.get_by_text("confirmed", exact=True)).to_be_visible()
        current = page.evaluate("JSON.parse(sessionStorage.getItem('getmyshow-session')).access")
        assert context.request.post(f"{frontend_url}/api/bookings/{first_other.json()['id']}/cancel", headers={"Authorization": f"Bearer {current}"}).status == 404
        page.get_by_role("button", name="Cancel booking", exact=True).click()
        page.get_by_role("dialog").get_by_role("button", name="Confirm cancellation").click()
        expect(page.get_by_text("Booking cancelled. Your seats have been returned.", exact=True)).to_be_visible()
        expect(page.get_by_role("button", name="Cancel booking", exact=True)).to_have_count(0)
        page.get_by_role("button", name="Discover", exact=True).click()
        expect(target_card.get_by_text("5 seats left", exact=True)).to_be_visible()
        page.get_by_role("button", name="Sign out", exact=True).click()
        assert page.evaluate("sessionStorage.getItem('getmyshow-session')") is None
        expect(page.get_by_role("button", name="Register now", exact=True)).to_be_visible()
        context.close(); browser.close()


def test_admin_duplicate_code_errors_and_mobile_form(frontend_url):
    _, _, admin, target, _ = user_and_events()
    token = str(AccessToken.for_user(admin))
    with sync_playwright() as p:
        browser, context = browser_context(p)
        page = context.new_page()
        login(page, frontend_url, admin.email)
        page.get_by_role("button", name="Manage events", exact=True).click()
        expect(page.get_by_role("heading", name="Past Showcase", exact=True)).to_be_visible()
        for label, value in {"Event code": target.event_code, "Event name": "Duplicate Attempt", "Venue": "Ahmedabad", "Category": "Concert", "Date and time": "2099-12-25T19:00", "Ticket price": "999", "Available seats": "10"}.items():
            page.get_by_label(label, exact=True).fill(value)
        page.get_by_role("button", name="Create event", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("already exists")
        page.get_by_role("button", name="Edit Ideas After Hours", exact=True).click()
        page.get_by_label("Event code", exact=True).fill(target.event_code)
        page.get_by_role("button", name="Save changes", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("already exists")
        data = context.request.get(f"{frontend_url}/api/events/manage", headers={"Authorization": f"Bearer {token}"}).json()
        assert len(data) == 4
        assert {event["event_code"] for event in data} == {"CHECK001", "CHECK002", "CHECK003", "CHECKPAST"}
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        context.close(); browser.close()


def test_loading_empty_and_real_network_failure_retry(frontend_url):
    customer = get_user_model().objects.create_user(username="empty-customer", email="empty.check@example.com", password="StagePass!47Bright")
    with sync_playwright() as p:
        browser, context = browser_context(p)
        page = context.new_page()
        held = []
        page.route("**/api/events", lambda route: held.append(route))
        login(page, frontend_url, customer.email)
        expect(page.get_by_role("status")).to_contain_text("Loading events")
        assert len(held) == 1
        held[0].continue_()
        page.unroute("**/api/events")
        expect(page.get_by_role("heading", name="No events found.", exact=True)).to_be_visible()
        page.get_by_role("button", name="My bookings", exact=True).click()
        expect(page.get_by_role("heading", name="Your next story is waiting.", exact=True)).to_be_visible()
        page.route("**/api/events", lambda route: route.abort("failed"))
        page.get_by_role("button", name="Discover", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("Cannot reach getMyShow")
        page.unroute("**/api/events")
        page.get_by_role("button", name="Try again", exact=True).click()
        expect(page.get_by_role("heading", name="No events found.", exact=True)).to_be_visible()
        context.close(); browser.close()
