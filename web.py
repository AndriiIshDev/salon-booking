from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import get_current_user
from database import engine
from models import Booking, Master, Salon, Service, User

router = APIRouter()


@router.get("/", include_in_schema=False)
def home():
    return FileResponse("index.html")


@router.get("/admin", include_in_schema=False)
def admin():
    return FileResponse("admin.html")


@router.get("/my/salons")
def my_salons(user: User = Depends(get_current_user)):
    with Session(engine) as session:
        query = select(Salon).where(Salon.owner_id == user.id).order_by(Salon.id)
        return [{"id": s.id, "name": s.name} for s in session.scalars(query)]


@router.get("/salons/{salon_id}/masters")
def list_masters(salon_id: int):
    with Session(engine) as session:
        query = select(Master).where(Master.salon_id == salon_id)
        return [{"id": m.id, "name": m.name} for m in session.scalars(query)]


@router.get("/salons/{salon_id}/services")
def list_services(salon_id: int):
    with Session(engine) as session:
        query = select(Service).where(Service.salon_id == salon_id)
        return [
            {"id": s.id, "name": f"{s.name}, {s.price} грн"}
            for s in session.scalars(query)
        ]


@router.get("/salons/{salon_id}/bookings")
def list_bookings(salon_id: int, user: User = Depends(get_current_user)):
    with Session(engine) as session:
        salon = session.get(Salon, salon_id)
        if salon is None:
            raise HTTPException(404, "Salon not found")
        if salon.owner_id != user.id:
            raise HTTPException(403, "This is not your salon")
        query = (
            select(Booking, Master.name)
            .join(Master, Booking.master_id == Master.id)
            .where(Master.salon_id == salon_id)
            .order_by(Booking.starts_at)
        )
        return [
            {
                "id": booking.id,
                "master": master,
                "client": booking.client_name,
                "starts_at": booking.starts_at,
            }
            for booking, master in session.execute(query)
        ]


@router.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: int, user: User = Depends(get_current_user)):
    with Session(engine) as session:
        booking = session.get(Booking, booking_id)
        if booking is None:
            raise HTTPException(404, "Booking not found")
        master = session.get(Master, booking.master_id)
        salon = session.get(Salon, master.salon_id)
        if salon.owner_id != user.id:
            raise HTTPException(403, "This is not your salon")
        session.delete(booking)
        session.commit()