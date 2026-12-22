import logging
from contextlib import nullcontext
from datetime import date, timedelta
from http import HTTPStatus

import pytest
from faker import Faker
from pydantic import TypeAdapter

from booker_tests.models.booking import Booking, BookingDates, BookingPatch, BookingSummary
from booker_tests.models.settings import settings

BASE_URL = settings.base_url
ENDPOINT_URL = f"{BASE_URL}/booking"

logger = logging.getLogger(__name__)


def create_booking_data(**kwargs):
    fake = Faker()
    start_date = fake.date_between(start_date="+1d", end_date="+1y")
    end_date = start_date + timedelta(fake.random_int(1, 30))

    return Booking(
        firstname=kwargs.get("firstname", fake.first_name()),
        lastname=kwargs.get("lastname", fake.last_name()),
        totalprice=fake.pyfloat(positive=True, left_digits=3, right_digits=0),
        depositpaid=fake.boolean(),
        bookingdates=BookingDates(
            checkin=kwargs.get("checkin", start_date), checkout=kwargs.get("checkout", end_date)
        ),
        additionalneeds=fake.text(200),
    )


def test_get_all_bookings(booking_factory, booking_api):
    booking = create_booking_data()
    booking_id = booking_factory(booking)
    response = booking_api.get_booking_ids()
    assert response.status_code == HTTPStatus.OK

    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    assert BookingSummary(bookingid=booking_id) in bookings


def test_get_bookings_by_name(booking_factory, booking_api):
    params = {"firstname": "Joe", "lastname": "Doe"}
    logger.info("Create two bookings for the same person (firstname, lastname) and one random")
    booking_1 = create_booking_data(**params)
    booking_id_1 = booking_factory(booking_1)
    booking_2 = create_booking_data(**params)
    booking_id_2 = booking_factory(booking_2)
    booking_3 = create_booking_data(firstname="Jack", lastname="Sparrow")
    booking_id_3 = booking_factory(booking_3)

    logger.info("Verify booking ids are retrieved correctly using query params")
    response = booking_api.get_booking_ids(params)
    assert response.status_code == HTTPStatus.OK
    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    returned_ids = {b.bookingid for b in bookings}
    assert {booking_id_1, booking_id_2}.issubset(returned_ids)
    assert booking_id_3 not in returned_ids


# @pytest.mark.xfail(reason="Seems like a bug or misunderstood implementation", raises=AssertionError)
def test_get_bookings_by_date(booking_factory, booking_api):
    params = {"checkin": date(2026, 12, 21), "checkout": date(2027, 1, 2)}
    logger.info("Create two bookings for the same period (checkin, checkout) and one random")
    booking_1 = create_booking_data(**params)
    booking_id_1 = booking_factory(booking_1)
    booking_2 = create_booking_data(**params)
    booking_id_2 = booking_factory(booking_2)
    booking_3 = create_booking_data(checking=date(2027, 3, 11), checkout=date(2027, 3, 15))
    booking_id_3 = booking_factory(booking_3)

    logger.info("Verify booking ids are retrieved correctly using query params")
    response = booking_api.get_booking_ids(
        params={"checkin": date(2026, 12, 20), "checkout": date(2027, 1, 3)}
    )
    assert response.status_code == HTTPStatus.OK
    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    returned_ids = {b.bookingid for b in bookings}
    assert {booking_id_1, booking_id_2}.issubset(returned_ids)
    assert booking_id_3 not in returned_ids


def test_alter_booking_no_access(booking_factory, booking_api):
    booking = create_booking_data()
    booking_id = booking_factory(booking)

    logger.info("Verify PUT action is forbidden without authentication")
    new_booking = create_booking_data()
    response = booking_api.update_booking(booking_id, new_booking)
    assert response.status_code == HTTPStatus.FORBIDDEN

    logger.info("Verify PATCH action is forbidden without authentication")
    response = booking_api.partial_update_booking(booking_id, BookingPatch(additionalneeds=""))
    assert response.status_code == HTTPStatus.FORBIDDEN

    logger.info("Verify DELETE action is forbidden without authentication")
    response = booking_api.delete_booking(booking_id)
    assert response.status_code == HTTPStatus.FORBIDDEN


def test_alter_booking_happy_path(booking_factory, booking_api_auth):
    booking = create_booking_data()
    booking_id = booking_factory(booking)

    logger.info("Verify PUT action is forbidden without authentication")
    new_booking = create_booking_data()
    response = booking_api_auth.update_booking(booking_id, new_booking)
    assert response.status_code == HTTPStatus.OK

    logger.info("Verify PATCH action is forbidden without authentication")
    response = booking_api_auth.partial_update_booking(booking_id, BookingPatch(additionalneeds=""))
    assert response.status_code == HTTPStatus.OK


def test_booking_full_cycle(booking_factory, booking_api_auth):
    booking = create_booking_data()
    booking_id = booking_factory(booking)

    logger.info("Get created booking by ID and validate response booking is the same as created")
    response = booking_api_auth.get_booking(booking_id)
    assert response.status_code == HTTPStatus.OK
    returned_booking = Booking.model_validate(response.json())
    assert returned_booking == booking

    logger.info("Delete booking, verify it cannot be retrieved after")
    response = booking_api_auth.delete_booking(booking_id)
    # TODO should be status OK
    assert response.status_code == HTTPStatus.CREATED

    response = booking_api_auth.get_booking(booking_id)
    assert response.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.parametrize(
    "checkin, checkout, check_context",
    [
        pytest.param("2026-12-10", "2026-12-12", nullcontext(), id="OK"),
        pytest.param(
            "2026-12-12",
            "2026-12-12",
            pytest.raises(AssertionError),
            id="checkin==checkout",
            marks=pytest.mark.xfail,
        ),
        pytest.param(
            "2026-12-15",
            "2026-12-12",
            pytest.raises(AssertionError),
            id="checkin>checkout",
            marks=pytest.mark.xfail,
        ),
    ],
)
def test_booking_date_boundaries(booking_factory, booking_api, checkin, checkout, check_context):
    booking = create_booking_data(checkin=checkin, checkout=checkout)
    with check_context:
        booking_factory(booking)
