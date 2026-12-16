import logging
from datetime import timedelta
from http import HTTPStatus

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
        bookingdates=BookingDates(checkin=start_date, checkout=end_date),
        additionalneeds=fake.text(200),
    )


def test_get_all_bookings(booking_factory, booking_api):
    booking = create_booking_data()
    booking_id = booking_factory(booking)
    response = booking_api.get_booking_ids()
    assert response.status_code == HTTPStatus.OK

    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    assert BookingSummary(bookingid=booking_id) in bookings


def test_get_bookings_for_name(booking_factory, booking_api):
    params = {"firstname": "Joe", "lastname": "Doe"}
    logger.info("Create two bookings for the same person (firstname, lastname)")
    booking_1 = create_booking_data(**params)
    booking_id_1 = booking_factory(booking_1)
    booking_2 = create_booking_data(**params)
    booking_id_2 = booking_factory(booking_2)

    logger.info("Verify booking ids are retrieved correctly using query params")
    response = booking_api.get_booking_ids(params)
    assert response.status_code == HTTPStatus.OK
    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    assert bookings == [
        BookingSummary(bookingid=booking_id_1),
        BookingSummary(bookingid=booking_id_2),
    ]


def test_alter_booking_no_access(booking_factory, booking_api):
    booking = create_booking_data()
    booking_id = booking_factory(booking)

    logger.info("Verify PUT action is forbidden without authentication")
    new_booking = create_booking_data()
    response = booking_api.update_booking(booking_id, new_booking)
    assert response.status_code == HTTPStatus.FORBIDDEN

    logger.info("Verify PATCH action is forbidden without authentication")
    # TODO use BookingPatch
    response = booking_api.partial_update_booking(booking_id, BookingPatch(additionalneeds=""))
    assert response.status_code == HTTPStatus.FORBIDDEN

    logger.info("Verify DELETE action is forbidden without authentication")
    response = booking_api.delete_booking(booking_id)
    assert response.status_code == HTTPStatus.FORBIDDEN


def test_booking_full_cycle(auth_token, booking_factory, booking_api_auth):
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
