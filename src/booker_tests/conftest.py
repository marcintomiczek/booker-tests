from http import HTTPStatus

import pytest
import requests

from booker_tests.models.settings import settings


@pytest.fixture(scope="session", autouse=True)
def healthcheck():
    response = requests.get(f"{settings.base_url}/ping")
    # TODO this is wrong response, should return 200
    assert response.status_code == HTTPStatus.CREATED


@pytest.fixture(scope="session")
def auth_token():
    headers = {"Content-Type": "application/json"}
    data = {"username": settings.username, "password": settings.password}
    response = requests.post(f"{settings.base_url}/auth", headers=headers, json=data)
    return response.json()["token"]
