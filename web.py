from fastapi import APIRouter
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Master, Service

router = APIRouter()


@router.get("/", include_in_schema=False)
def home():
    return FileResponse("index.html")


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