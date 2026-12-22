import logging

import pytest
from playwright.sync_api import Page, expect

from booker_tests.models.settings import ui_settings
from booker_tests.ui import make_guest, make_inquiry, make_stay_dates
from booker_tests.ui.pages import AdminPage, HomePage, ReservationPage

logger = logging.getLogger(__name__)


@pytest.fixture
def home_page(page: Page) -> HomePage:
    page.set_default_navigation_timeout(5000)
    page.set_default_timeout(10000)
    page.on("response", log_failed_response)
    home = HomePage(page, ui_settings.base_url)
    home.open()
    logger.info("Verify page title")
    expect(page).to_have_title("Restful-booker-platform demo", timeout=5000)

    return home


def log_failed_response(response) -> None:
    if response.status >= 400:
        try:
            body = response.text()
        except Exception:
            body = "<unavailable>"
        logger.error("HTTP %s on %s -> %s", response.status, response.url, body)


@pytest.mark.e2e
class TestWebUI:
    """Web UI tests."""

    def test_reservation(self, page: Page, home_page):
        guest = make_guest()

        checkin, checkout = make_stay_dates()
        home_page.check_availability(checkin, checkout)
        home_page.select_room()

        reservation = ReservationPage(page)
        reservation.reserve(guest)

        expect(reservation.confirmed_heading).to_be_visible()
        reservation.return_home()

        expect(page).to_have_url(home_page.base_url)
        expect(home_page.check_availability_btn).to_be_visible()

    def test_make_inquire(self, page: Page, home_page):
        inquiry = make_inquiry()

        home_page.make_inquiry(inquiry)
        expect(home_page.inquiry_sent_heading).to_be_visible()
        home_page.open_admin()

        admin = AdminPage(page)
        admin.login(ui_settings.username, ui_settings.password)
        admin.open_messages_list()

        message_row = admin.row_for_subject(inquiry.subject)
        expect(message_row).to_be_visible()

        admin.open_message(inquiry.subject)
        expect(admin.message_modal).to_contain_text(inquiry.name)
        expect(admin.message_modal).to_contain_text(inquiry.email)
        expect(admin.message_modal).to_contain_text(inquiry.phone)
        expect(admin.message_modal).to_contain_text(inquiry.description)

        admin.close_modal()
        expect(admin.message_modal).to_be_hidden()
        admin.delete_message(inquiry.subject)
        expect(message_row).to_have_count(0)
