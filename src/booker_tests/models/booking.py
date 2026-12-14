from datetime import date
from typing import TypedDict

from pydantic import BaseModel


class BookingDates(TypedDict, total=True):
    checkin: date
    checkout: date


class Booking(BaseModel):
    firstname: str
    lastname: str
    totalprice: float
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None
