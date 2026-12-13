"""Real production-build browser flow; all records live in test_event_booking.

Run after npm run build with requirements-browser.txt installed. No mocked APIs.
Use GETMYSHOW_BROWSER_CHANNEL=chromium for Playwright's installed Chromium;
Windows defaults to the already-installed Microsoft Edge.
"""

import os
import re
from pathlib import Path
import shutil
import socket
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from django.contrib.auth import get_user_model
from django.db import connection, connections
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright
from rest_framework_simplejwt.tokens import AccessToken

from bookings.models import Booking
from events.models import Event

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "docs" / "screenshots"
pytestmark = pytest.mark.django_db(transaction=True)


def database_value(query):
    # Playwright's sync dispatcher runs an event loop; keep synchronous ORM
    # verification on a separate database connection rather than disabling
    # Django's async-safety checks.
    def read():
        try:
            return query()
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=1) as worker:
        return worker.submit(read).result(timeout=10)


@pytest.fixture
def frontend_url(live_server):
    with socket.socket() as available:
        available.bind(("127.0.0.1", 0))
        port = available.getsockname()[1]
    url = f"http://127.0.0.1:{port}"
    process = subprocess.Popen(
        [shutil.which("node"), str(ROOT / "frontend/node_modules/vite/bin/vite.js"),
         "preview", "--host", "127.0.0.1", "--port", str(port), "--strictPort"],
        cwd=ROOT / "frontend",
        env={**os.environ, "GETMYSHOW_API_TARGET": live_server.url},
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )
    try:
        deadline = time.monotonic() + 30
        while True:
            try:
                with urlopen(url, timeout=1) as response:
                    assert response.status == 200
                break
            except (URLError, TimeoutError):
                if time.monotonic() > deadline or process.poll() is not None:
                    raise RuntimeError("Vite preview did not start. Build the frontend first.")
                time.sleep(.1)
        yield url
    finally:
        process.terminate()
        process.wait(timeout=10)


def test_complete_local_application_with_real_apis(frontend_url):
    assert connection.settings_dict["NAME"] == "test_event_booking"
    admin = get_user_model().objects.create_user(
        username="browser-admin", first_name="Alex Admin", email="admin.browser@example.com",
        password="StagePass!47Bright", is_staff=True,
    )
    SHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        channel = os.getenv("GETMYSHOW_BROWSER_CHANNEL", "msedge" if os.name == "nt" else "chromium")
        browser = playwright.chromium.launch(headless=True, **({} if channel == "chromium" else {"channel": channel}))
        context = browser.new_context(viewport={"width": 1440, "height": 1000}, timezone_id="Asia/Kolkata", reduced_motion="reduce")
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        def screenshot(name):
            expect(page.get_by_role("status").filter(has_text=re.compile(r"^Loading "))).to_have_count(0)
            page.evaluate("document.activeElement instanceof HTMLElement && document.activeElement.blur()")
            modal = page.locator("dialog[open]").count() > 0
            if not modal:
                page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
            page.screenshot(path=str(SHOTS / name), full_page=not modal)

        page.goto(frontend_url)
        expect(page.get_by_role("button", name="Register now")).to_be_visible()
        screenshot("landing.png")
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.get_by_label("Email", exact=True).fill("admin.browser@example.com")
        page.get_by_label("Password", exact=True).fill("incorrect-password")
        page.get_by_role("button", name="Sign in", exact=True).click()
        expect(page.get_by_role("alert")).to_contain_text("Invalid email or password")
        page.get_by_label("Password", exact=True).fill("StagePass!47Bright")
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.get_by_role("button", name="Manage events", exact=True).click()

        def create(code, name, category="Concert", price="999", seats="100"):
            page.get_by_label("Event code", exact=True).fill(code)
            page.get_by_label("Event name", exact=True).fill(name)
            page.get_by_label("Venue", exact=True).fill("Ahmedabad")
            page.get_by_label("Category", exact=True).fill(category)
            date = timezone.localtime(timezone.now() + timedelta(days=12)).replace(hour=19, minute=0, second=0, microsecond=0)
            page.get_by_label("Date and time", exact=True).fill(date.strftime("%Y-%m-%dT%H:%M"))
            page.get_by_label("Ticket price", exact=True).fill(price)
            page.get_by_label("Available seats", exact=True).fill(seats)
            page.get_by_role("button", name="Create event", exact=True).click()
            expect(page.get_by_role("heading", name=name, exact=True)).to_be_visible()

        create("GMS001", "Ahmedabad Music Festival")
        page.get_by_role("button", name="Edit Ahmedabad Music Festival", exact=True).click()
        page.get_by_label("Venue", exact=True).fill("Riverfront, Ahmedabad")
        page.get_by_role("button", name="Save changes", exact=True).click()
        expect(page.get_by_text("Event updated.", exact=True)).to_be_visible()
        page.get_by_role("button", name="Add seats to Ahmedabad Music Festival", exact=True).click()
        page.get_by_role("dialog").get_by_label("Seats to add").fill("50")
        page.get_by_role("dialog").get_by_role("button", name="Add seats", exact=True).click()
        expect(page.get_by_text("Seats added.", exact=True)).to_be_visible()
        assert database_value(lambda: Event.objects.get(event_code="GMS001").available_seats) == 150
        create("GMS002", "Ideas After Hours", "Conference", "499", "40")
        create("GMS003", "Midnight Jazz", "Concert", "799", "0")
        create("TEMP", "Pop-up Show")
        page.get_by_role("button", name="Delete Pop-up Show", exact=True).click()
        page.get_by_role("dialog").get_by_role("button", name="Confirm deletion").click()
        expect(page.get_by_role("heading", name="Pop-up Show", exact=True)).to_have_count(0)
        screenshot("admin.png")
        page.get_by_role("button", name="Sign out", exact=True).click()

        page.get_by_role("button", name="Register now", exact=True).click()
        screenshot("registration.png")
        page.get_by_label("Full name", exact=True).fill("Avery Morgan")
        page.get_by_label("Email", exact=True).fill("avery.browser@example.com")
        page.get_by_label("Password", exact=True).fill("StagePass!47Bright")
        page.get_by_label("Confirm password", exact=True).fill("StagePass!47Bright")
        page.get_by_role("button", name="Create account", exact=True).click()
        expect(page.get_by_text("Account created. Sign in to continue.", exact=True)).to_be_visible()
        page.get_by_label("Password", exact=True).fill("StagePass!47Bright")
        page.get_by_role("button", name="Sign in", exact=True).click()
        expect(page.get_by_role("heading", name="Ahmedabad Music Festival", exact=True)).to_be_visible()
        expect(page.get_by_role("button", name="Manage events", exact=True)).to_have_count(0)
        expect(page.get_by_role("button", name="Sold out", exact=True)).to_be_disabled()
        screenshot("discovery.png")
        page.set_viewport_size({"width": 390, "height": 844})
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        screenshot("mobile.png")
        page.set_viewport_size({"width": 1440, "height": 1000})

        page.get_by_label("Event name", exact=True).fill("music")
        page.get_by_label("Maximum price", exact=True).fill("1000")
        page.get_by_role("button", name="Search events", exact=True).click()
        expect(page.get_by_role("heading", name="Ideas After Hours", exact=True)).to_have_count(0)
        page.get_by_role("button", name="Book Ahmedabad Music Festival", exact=True).click()
        page.get_by_role("dialog").get_by_label("Tickets", exact=True).fill("2")
        screenshot("booking-confirmation.png")
        page.get_by_role("dialog").get_by_role("button", name="Confirm booking", exact=True).click()
        expect(page.get_by_text("Booking confirmed. View your tickets in My bookings.", exact=True)).to_be_visible()
        assert database_value(lambda: Event.objects.get(event_code="GMS001").available_seats) == 148
        page.get_by_role("button", name="My bookings", exact=True).click()
        expect(page.get_by_text("Original booking total", exact=True)).to_be_visible()
        assert database_value(lambda: Booking.objects.get().total_price) == 1998
        screenshot("my-bookings.png")
        page.get_by_role("button", name="Cancel booking", exact=True).click()
        page.get_by_role("dialog").get_by_role("button", name="Confirm cancellation", exact=True).click()
        expect(page.get_by_text("Booking cancelled. Your seats have been returned.", exact=True)).to_be_visible()
        assert database_value(lambda: Event.objects.get(event_code="GMS001").available_seats) == 150
        assert database_value(lambda: Booking.objects.get().status) == "cancelled"
        expect(page.get_by_role("button", name="Cancel booking", exact=True)).to_have_count(0)
        screenshot("cancellation.png")

        page.get_by_role("button", name="Sign out", exact=True).click()
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.get_by_label("Email", exact=True).fill("admin.browser@example.com")
        page.get_by_label("Password", exact=True).fill("StagePass!47Bright")
        page.get_by_role("button", name="Sign in", exact=True).click()
        page.get_by_role("button", name="Manage events", exact=True).click()
        page.get_by_role("button", name="Delete Ahmedabad Music Festival", exact=True).click()
        page.get_by_role("dialog").get_by_role("button", name="Confirm deletion", exact=True).click()
        expect(page.get_by_role("dialog").get_by_role("alert")).to_contain_text("booking history cannot be deleted")
        page.get_by_role("button", name="Close dialog", exact=True).click()

        token = AccessToken.for_user(admin)
        token.set_exp(from_time=timezone.now() - timedelta(minutes=10), lifetime=timedelta(minutes=1))
        page.evaluate("token => { const session = JSON.parse(sessionStorage.getItem('getmyshow-session')); session.access = token; sessionStorage.setItem('getmyshow-session', JSON.stringify(session)); }", str(token))
        page.reload()
        expect(page.get_by_text("Your session expired. Sign in again.", exact=True)).to_be_visible()
        expect(page.get_by_label("Email", exact=True)).to_be_visible()
        assert not errors, errors
        context.close()
        browser.close()
