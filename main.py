from decimal import Decimal

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import get_current_user
from auth import router as auth_router
from bookings import router
from database import engine
from models import Master, Salon, Service, User

app = FastAPI(title="Salon Booking")
app.include_router(router)
app.include_router(auth_router)


def get_session():
    with Session(engine) as session:
        yield session


class SalonIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class SalonOut(SalonIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class MasterIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class MasterOut(MasterIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    salon_id: int


class ServiceIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    duration_minutes: int = Field(gt=0, le=480)


class ServiceOut(ServiceIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    salon_id: int


def save(session: Session, item):
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


def check_owner(session: Session, salon_id: int, user: User):
    salon = session.get(Salon, salon_id)
    if salon is None:
        raise HTTPException(404, "Salon not found")
    if salon.owner_id != user.id:
        raise HTTPException(403, "This is not your salon")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/salons", response_model=SalonOut, status_code=201)
def create_salon(
    data: SalonIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    return save(session, Salon(name=data.name, owner_id=user.id))


@app.get("/salons", response_model=list[SalonOut])
def list_salons(session: Session = Depends(get_session)):
    return session.scalars(select(Salon).order_by(Salon.id)).all()


@app.post("/salons/{salon_id}/masters", response_model=MasterOut, status_code=201)
def create_master(
    salon_id: int,
    data: MasterIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    check_owner(session, salon_id, user)
    return save(session, Master(salon_id=salon_id, **data.model_dump()))


@app.post("/salons/{salon_id}/services", response_model=ServiceOut, status_code=201)
def create_service(
    salon_id: int,
    data: ServiceIn,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    check_owner(session, salon_id, user)
    return save(session, Service(salon_id=salon_id, **data.model_dump()))
from web import router as web_router
app.include_router(web_router)
