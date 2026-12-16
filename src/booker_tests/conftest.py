from http import HTTPStatus

import pytest
import requests

from booker_tests.api import BookingApi
from booker_tests.models.settings import settings

BASE_URL = settings.base_url


@pytest.fixture
def booking_api():
    api = BookingApi()
    yield api
    api.close()


@pytest.fixture(scope="session", autouse=True)
def healthcheck():
    response = requests.get(f"{BASE_URL}/ping")
    # TODO this is wrong response, should return 200
    assert response.status_code == HTTPStatus.CREATED


@pytest.fixture(scope="session")
def auth_token():
    headers = {"Content-Type": "application/json"}
    data = {"username": settings.username, "password": settings.password}
    response = requests.post(f"{BASE_URL}/auth", headers=headers, json=data)
    return response.json()["token"]


@pytest.fixture
def booking_factory(auth_token):
    created_bookings = []
    endpoint = f"{BASE_URL}/booking"
    headers = {"Content-Type": "application/json", "Cookie": f"token={auth_token}"}

    def _create(booking):
        response = requests.post(endpoint, json=booking.model_dump(mode="json"), headers=headers)
        # TODO should be status 201
        assert response.status_code == HTTPStatus.OK
        booking_id = response.json()["bookingid"]
        created_bookings.append(booking_id)
        return booking_id

    yield _create

    for id_ in created_bookings:
        requests.delete(f"{endpoint}/{id_}", headers=headers)
