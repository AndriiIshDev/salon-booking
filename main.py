from fastapi import Depends, FastAPI
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import Salon

app = FastAPI(title="Salon Booking")


def get_session():
    with Session(engine) as session:
        yield session


class SalonIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class SalonOut(SalonIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/salons", response_model=SalonOut, status_code=201)
def create_salon(data: SalonIn, session: Session = Depends(get_session)):
    salon = Salon(name=data.name)
    session.add(salon)
    session.commit()
    session.refresh(salon)
    return salon


@app.get("/salons", response_model=list[SalonOut])
def list_salons(session: Session = Depends(get_session)):
    return session.scalars(select(Salon).order_by(Salon.id)).all()