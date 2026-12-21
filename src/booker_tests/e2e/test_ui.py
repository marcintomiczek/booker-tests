import logging
from datetime import date, timedelta

import pytest
from faker import Faker
from playwright.sync_api import Page, expect

logger = logging.getLogger(__name__)


def create_inquiry_data():
    fake = Faker()
    return fake.first_name(), fake.last_name(), fake.email(), "123456789012"


@pytest.mark.e2e
class TestWebUI:
    """Web UI tests."""

    @staticmethod
    def format_datepicker_label(target_date: date) -> str:
        # Matches "Choose Monday, 21 December" across both Windows and Linux
        return f"Choose {target_date:%A}, {target_date.day} {target_date:%B}"

    # @pytest.mark.browser_context_args(ignore_https_errors=True)
    def test_page(self, page: Page):
        url = "https://automationintesting.online/"

        checkin = date.today() + timedelta(days=5)
        checkout = checkin + timedelta(days=2)

        page.set_default_navigation_timeout(5000)
        page.set_default_timeout(10000)

        page.goto(url, wait_until="load", timeout=5000)

        logger.info("Verify page title")
        expect(page).to_have_title("Restful-booker-platform demo", timeout=5000)

        # Select Check-In and Check-Out dates via calendar gridcells
        date_inputs = page.locator(".react-datepicker__input-container input")
        date_inputs.nth(0).click()
        page.get_by_role("gridcell", name=self.format_datepicker_label(checkin)).click()

        date_inputs.nth(1).click()
        page.get_by_role("gridcell", name=self.format_datepicker_label(checkout)).click()

        page.get_by_role("button", name="Check Availability").click()

        # Pick the first available room and proceed to reservation form
        book_now_link = page.get_by_role("link", name="Book now").nth(1)
        expect(book_now_link).to_be_visible()
        book_now_link.click()

        page.get_by_role("button", name="Reserve Now").click()

        firstname, lastname, email, phone = create_inquiry_data()
        # Fill guest details (no need to click or Tab before .fill())
        page.get_by_role("textbox", name="Firstname").fill(firstname)
        page.get_by_role("textbox", name="Lastname").fill(lastname)
        page.get_by_role("textbox", name="Email").fill(email)
        page.get_by_role("textbox", name="Phone").fill(phone)

        page.get_by_role("button", name="Reserve Now").click()

        # Assert confirmation before returning home
        expect(page.get_by_role("heading", name="Booking Confirmed")).to_be_visible()
        page.get_by_role("link", name="Return home").click()

        expect(page).to_have_url(url)
        expect(page.get_by_role("button", name="Check Availability")).to_be_visible()
