from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import engine
from models import Booking, Master, Salon, Service


def test_double_booking_is_rejected():
    with Session(engine) as session:
        salon = Salon(name="Test salon")
        session.add(salon)
        session.flush()

        master = Master(salon_id=salon.id, name="Anna")
        service = Service(
            salon_id=salon.id, name="Haircut", price=500, duration_minutes=60
        )
        session.add_all([master, service])
        session.flush()

        def booking(client):
            return Booking(
                master_id=master.id,
                service_id=service.id,
                client_name=client,
                starts_at=datetime(2027, 1, 11, 10, tzinfo=timezone.utc),
                ends_at=datetime(2027, 1, 11, 11, tzinfo=timezone.utc),
            )

        session.add(booking("First"))
        session.flush()

        session.add(booking("Second"))
        with pytest.raises(IntegrityError):
            session.flush()

        session.rollback()