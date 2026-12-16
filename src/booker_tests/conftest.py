from http import HTTPStatus

import httpx2
import pytest

from booker_tests.api import BookingApi
from booker_tests.models.settings import settings

BASE_URL = settings.base_url


@pytest.fixture
def booking_api():
    api = BookingApi()
    yield api
    api.close()


@pytest.fixture
def booking_api_auth(auth_token):
    api = BookingApi(token=auth_token)
    yield api
    api.close()


@pytest.fixture(scope="session", autouse=True)
def healthcheck():
    response = httpx2.get(f"{BASE_URL}/ping")
    # TODO this is wrong response, should return 200
    assert response.status_code == HTTPStatus.CREATED


@pytest.fixture(scope="session")
def auth_token():
    headers = {"Content-Type": "application/json"}
    data = {"username": settings.username, "password": settings.password}
    response = httpx2.post(f"{BASE_URL}/auth", headers=headers, json=data)
    return response.json()["token"]


@pytest.fixture
def booking_factory(booking_api_auth):
    created_bookings = []

    def _create(booking):
        response = booking_api_auth.create_booking(booking)
        # TODO should be status 201
        assert response.status_code == HTTPStatus.OK
        booking_id = response.json()["bookingid"]
        created_bookings.append(booking_id)
        return booking_id

    yield _create

    for id_ in created_bookings:
        # Ignore response (can be already deleted - error status 405)
        booking_api_auth.delete_booking(id_)
