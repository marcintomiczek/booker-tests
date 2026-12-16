from datetime import timedelta
from http import HTTPStatus

import requests
from faker import Faker
from pydantic import TypeAdapter

from booker_tests.models.booking import Booking, BookingDates, BookingSummary
from booker_tests.models.settings import settings

BASE_URL = settings.base_url
ENDPOINT_URL = f"{BASE_URL}/booking"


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
    booking_1 = create_booking_data(**params)
    booking_id_1 = booking_factory(booking_1)
    booking_2 = create_booking_data(**params)
    booking_id_2 = booking_factory(booking_2)

    response = booking_api.get_booking_ids(params)
    assert response.status_code == HTTPStatus.OK

    bookings = TypeAdapter(list[BookingSummary]).validate_python(response.json())
    assert bookings == [
        BookingSummary(bookingid=booking_id_1),
        BookingSummary(bookingid=booking_id_2),
    ]


def test_alter_booking_no_access(booking_factory):
    headers = {"Content-Type": "application/json"}
    booking = create_booking_data()
    booking_id = booking_factory(booking)

    # PUT
    new_booking = create_booking_data()
    response = requests.put(
        f"{ENDPOINT_URL}/{booking_id}",
        json=new_booking.model_dump(mode="json"),
        headers=headers,
    )
    assert response.status_code == HTTPStatus.FORBIDDEN

    # PATCH
    response = requests.put(
        f"{ENDPOINT_URL}/{booking_id}",
        json={"additionalneeds": ""},
        headers=headers,
    )
    assert response.status_code == HTTPStatus.FORBIDDEN

    # DELETE
    response = requests.delete(f"{ENDPOINT_URL}/{booking_id}", headers=headers)
    assert response.status_code == HTTPStatus.FORBIDDEN


def test_booking_full_cycle(auth_token, booking_factory):
    headers_no_auth = {"Content-Type": "application/json"}
    headers = {"Content-Type": "application/json", "Cookie": f"token={auth_token}"}

    booking = create_booking_data()
    booking_id = booking_factory(booking)
    response = requests.get(f"{ENDPOINT_URL}/{booking_id}", headers=headers_no_auth)
    assert response.status_code == HTTPStatus.OK

    returned_booking = Booking.model_validate(response.json())
    assert returned_booking == booking

    response = requests.delete(f"{ENDPOINT_URL}/{booking_id}", headers=headers)
    # TODO should be status OK
    assert response.status_code == HTTPStatus.CREATED

    response = requests.get(f"{ENDPOINT_URL}/{booking_id}", headers=headers_no_auth)
    assert response.status_code == HTTPStatus.NOT_FOUND
