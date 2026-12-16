import httpx2
from pydantic import BaseModel

from booker_tests.models.settings import settings

BASE_URL = settings.base_url
ENDPOINT_URL = f"{BASE_URL}/booking"


class BookingApi:
    def __init__(self, base_url=BASE_URL, token=None):
        cookies = {"token": token} if token else None
        self.client = httpx2.Client(
            base_url=base_url.rstrip("/"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            cookies=cookies,
            timeout=5.0,
        )

    def close(self) -> None:
        self.client.close()

    @staticmethod
    def _serialize(payload: BaseModel | dict) -> dict:
        if isinstance(payload, BaseModel):
            return payload.model_dump(mode="json", exclude_unset=True)
        return payload

    def get_booking_ids(self, params=None):
        return self.client.get("/booking", params=params)

    def get_booking(self, id_):
        return self.client.get(f"/booking/{id_}")

    def create_booking(self, data):
        return self.client.post("/booking", json=self._serialize(data))

    def update_booking(self, id_, data):
        return self.client.put(f"/booking/{id_}", json=self._serialize(data))

    def partial_update_booking(self, id_, data):
        return self.client.patch(f"/booking/{id_}", json=self._serialize(data))

    def delete_booking(self, id_):
        return self.client.delete(f"/booking/{id_}")
