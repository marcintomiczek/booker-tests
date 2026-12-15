from datetime import date

from pydantic import BaseModel


class BookingSummary(BaseModel):
    bookingid: int


class BookingDates(BaseModel):
    checkin: date
    checkout: date


class Booking(BaseModel):
    firstname: str
    lastname: str
    totalprice: float
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None
