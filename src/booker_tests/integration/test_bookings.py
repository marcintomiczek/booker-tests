from booker_tests.models.booking import Booking

import requests

ENDPOINT_URL = "https://restful-booker.herokuapp.com/booking"


def test_get_all_bookings():
    response = requests.get(ENDPOINT_URL)
    assert response.status_code == 200
    assert response.json()


def test_get_specific_booking():
    response = requests.get(f"{ENDPOINT_URL}/1")
    assert response.status_code == 200

    content = Booking(**response.json())
    assert content


def test_create_booking_no_access():
    booking = {
        "firstname": "Mary",
        "lastname": "Ericsson",
        "totalprice": 540,
        "depositpaid": True,
        "bookingdates": {"checkin": "2017-12-20", "checkout": "2024-11-07"},
    }
    response = requests.post(
        ENDPOINT_URL, data=booking, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
