from dataclasses import dataclass
from datetime import date, timedelta
from uuid import uuid4

from faker import Faker


@dataclass(frozen=True)
class GuestData:
    firstname: str
    lastname: str
    email: str
    phone: str


@dataclass(frozen=True)
class InquiryData:
    name: str
    email: str
    phone: str
    subject: str
    description: str


def make_guest() -> GuestData:
    fake = Faker()
    return GuestData(
        firstname=fake.first_name(),
        lastname=fake.last_name(),
        email=fake.email(),
        phone=fake.numerify("###########"),
    )


def make_inquiry() -> InquiryData:
    fake = Faker()
    return InquiryData(
        name=fake.name(),
        email=fake.email(),
        phone=fake.numerify("###########"),
        subject=f"Inquiry {uuid4().hex[:6]}",
        description=fake.sentence(nb_words=8),
    )


def make_stay_dates(offset_days: int = 5, nights: int = 2) -> tuple[date, date]:
    checkin = date.today() + timedelta(days=offset_days)
    return checkin, checkin + timedelta(days=nights)
