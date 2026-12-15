from http import HTTPStatus

import pytest
import requests
from pydantic import TypeAdapter

from booker_tests.models.booking import Booking, BookingDates, BookingSummary
from booker_tests.models.settings import settings

BASE_URL = settings.base_url
ENDPOINT_URL = f"{BASE_URL}/booking"

# TODO create fixture for new booking, it is always needed (Faker?)
# TODO filtering all bookings via query


def test_get_all_bookings():
    response = requests.get(ENDPOINT_URL)
    assert response.status_code == HTTPStatus.OK

    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    assert len(bookings) > 0


# TODO auth only required on PUT, PATCH and DELETE
@pytest.mark.xfail(reason="Should require authentication", raises=AssertionError)
def test_create_booking_no_access():
    booking = Booking(
        firstname="John",
        lastname="Doe",
        totalprice=100,
        depositpaid=False,
        bookingdates=BookingDates(checkin="2017-12-20", checkout="2024-11-07"),
    )
    response = requests.post(
        ENDPOINT_URL,
        json=booking.model_dump(mode="json"),
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == HTTPStatus.FORBIDDEN


def test_booking_full_cycle(auth_token):
    headers = {"Content-Type": "application/json", "Cookie": f"token={auth_token}"}
    booking = Booking(
        firstname="John",
        lastname="Doe",
        totalprice=100,
        depositpaid=False,
        bookingdates=BookingDates(checkin="2017-12-20", checkout="2024-11-07"),
        additionalneeds="yes",
    )
    response = requests.post(ENDPOINT_URL, json=booking.model_dump(mode="json"), headers=headers)
    # TODO should be status 201
    assert response.status_code == HTTPStatus.OK

    booking_id = response.json()["bookingid"]
    response = requests.get(f"{ENDPOINT_URL}/{booking_id}", headers=headers)
    assert response.status_code == HTTPStatus.OK

    returned_booking = Booking.model_validate(response.json())
    assert returned_booking == booking

    response = requests.delete(f"{ENDPOINT_URL}/{booking_id}", headers=headers)
    # TODO should be status OK
    assert response.status_code == HTTPStatus.CREATED

    response = requests.get(f"{ENDPOINT_URL}/{booking_id}", headers=headers)
    assert response.status_code == HTTPStatus.NOT_FOUND
