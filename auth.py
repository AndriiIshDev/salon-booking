from fastapi import APIRouter, Depends, HTTPException
from pwdlib import PasswordHash
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import engine
from models import User

router = APIRouter()
password_hash = PasswordHash.recommended()


def get_session():
    with Session(engine) as session:
        yield session


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


@router.post("/register", status_code=201)
def register(data: RegisterIn, session: Session = Depends(get_session)):
    user = User(
        email=data.email.lower(),
        password_hash=password_hash.hash(data.password),
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return {"id": user.id, "email": user.email}