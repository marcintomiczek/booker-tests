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


class BookingDatesPatch(BaseModel):
    checkin: date | None = None
    checkout: date | None = None


class BookingPatch(BaseModel):
    firstname: str | None = None
    lastname: str | None = None
    totalprice: float | None = None
    depositpaid: bool | None = None
    bookingdates: BookingDatesPatch | None = None
    additionalneeds: str | None = None


class BookingCreateResponse(BaseModel):
    bookingid: int
    booking: Booking
