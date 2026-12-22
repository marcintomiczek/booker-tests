from datetime import date

from playwright.sync_api import Locator, Page

from . import GuestData, InquiryData


class HomePage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url
        self.check_availability_btn = page.get_by_role("button", name="Check Availability")
        self.inquiry_sent_heading = page.get_by_role("heading", name="Thanks for getting in touch")

    def open(self):
        self.page.goto(self.base_url, wait_until="load", timeout=5000)

    @staticmethod
    def format_datepicker_label(target_date: date) -> str:
        # Matches "Choose Monday, 21 December" across both Windows and Linux
        return f"Choose {target_date:%A}, {target_date.day} {target_date:%B}"

    def check_availability(self, checkin, checkout):
        date_inputs = self.page.locator(".react-datepicker__input-container input")
        date_inputs.nth(0).click()
        self.page.get_by_role("gridcell", name=self.format_datepicker_label(checkin)).click()

        date_inputs.nth(1).click()
        self.page.get_by_role("gridcell", name=self.format_datepicker_label(checkout)).click()
        self.page.get_by_role("button", name="Check Availability").click()

    def select_room(self):
        self.page.get_by_role("link", name="Book now").nth(1).click()

    def make_inquiry(self, inquiry: InquiryData):
        self.page.locator("#navbarNav").get_by_role("link", name="Contact").click()
        self.page.get_by_test_id("ContactName").fill(inquiry.name)
        self.page.get_by_test_id("ContactEmail").fill(inquiry.email)
        self.page.get_by_test_id("ContactPhone").fill(inquiry.phone)
        self.page.get_by_test_id("ContactSubject").fill(inquiry.subject)
        self.page.get_by_test_id("ContactDescription").fill(inquiry.description)
        self.page.get_by_role("button", name="Submit").click()

    def open_admin(self):
        self.page.get_by_role("link", name="Admin", exact=True).click()


class ReservationPage:
    def __init__(self, page: Page):
        self.page = page
        self.confirmed_heading = page.get_by_role("heading", name="Booking Confirmed")

    def reserve(self, guest: GuestData):
        self.page.get_by_role("button", name="Reserve Now").click()
        self.page.get_by_role("textbox", name="Firstname").fill(guest.firstname)
        self.page.get_by_role("textbox", name="Lastname").fill(guest.lastname)
        self.page.get_by_role("textbox", name="Email").fill(guest.email)
        self.page.get_by_role("textbox", name="Phone").fill(guest.phone)

        self.page.get_by_role("button", name="Reserve Now").click()

    def return_home(self):
        self.page.get_by_role("link", name="Return home").click()


class AdminPage:
    def __init__(self, page: Page):
        self.page = page

    def login(self, username: str, password: str):
        self.page.get_by_role("textbox", name="Username").fill(username)
        self.page.get_by_role("textbox", name="Password").fill(password)
        self.page.get_by_role("button", name="Login").click()

    @property
    def message_modal(self):
        return self.page.get_by_test_id("message")

    def open_messages_list(self):
        self.page.get_by_role("link", name="Messages").click()

    def row_for_subject(self, subject: str) -> Locator:
        return self.page.locator(".row", has_text=subject).first

    def open_message(self, subject):
        self.row_for_subject(subject).get_by_text(subject).click()

    def close_modal(self) -> None:
        self.page.get_by_test_id("message").get_by_role("button", name="Close").click()

    def delete_message(self, subject: str) -> None:
        self.row_for_subject(subject).locator("[data-testid^='DeleteMessage']").click()
