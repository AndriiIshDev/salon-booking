from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import engine
from models import Booking, Master, Service
from slots import free_slots

router = APIRouter()
TZ = ZoneInfo("Europe/Kyiv")


def get_session():
    with Session(engine) as session:
        yield session


class BookingIn(BaseModel):
    master_id: int
    service_id: int
    client_name: str = Field(min_length=1, max_length=100)
    starts_at: AwareDatetime


def find_slots(session: Session, master_id: int, service_id: int, day: date):
    master = session.get(Master, master_id)
    service = session.get(Service, service_id)
    if master is None or service is None or master.salon_id != service.salon_id:
        raise HTTPException(404, "Master or service not found")

    work_start = datetime.combine(day, time(10), TZ)
    work_end = datetime.combine(day, time(18), TZ)
    rows = session.execute(
        select(Booking.starts_at, Booking.ends_at).where(
            Booking.master_id == master_id,
            Booking.starts_at < work_end,
            Booking.ends_at > work_start,
        )
    ).all()
    busy = [(row.starts_at, row.ends_at) for row in rows]
    duration = timedelta(minutes=service.duration_minutes)
    slots = free_slots(work_start, work_end, busy, duration)
    now = datetime.now(TZ)
    return [slot for slot in slots if slot > now], duration


@router.get("/masters/{master_id}/slots")
def get_slots(
    master_id: int,
    service_id: int,
    day: date,
    session: Session = Depends(get_session),
):
    slots, _ = find_slots(session, master_id, service_id, day)
    return slots


@router.post("/bookings", status_code=201)
def create_booking(data: BookingIn, session: Session = Depends(get_session)):
    day = data.starts_at.astimezone(TZ).date()
    slots, duration = find_slots(session, data.master_id, data.service_id, day)
    if data.starts_at not in slots:
        raise HTTPException(409, "This time is not available")

    booking = Booking(**data.model_dump(), ends_at=data.starts_at + duration)
    session.add(booking)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(409, "This time is already booked")
    return {"id": booking.id, "starts_at": data.starts_at}