"""Интеграционный тест book_room на реальной базе PostgreSQL."""

from datetime import datetime

import pytest

from app.models import Booking, Room
from app.repositories import BookingRepository, RoomRepository
from app.service import book_room


@pytest.mark.integration
def test_book_room_persists_booking(db_session):
    room = Room(name="Тестовая переговорная", capacity=8)
    db_session.add(room)
    db_session.flush()

    start = datetime(2027, 4, 1, 14, 0)
    end = datetime(2027, 4, 1, 15, 0)

    created = book_room(
        room.id,
        "Мария",
        start,
        end,
        RoomRepository(db_session),
        BookingRepository(db_session),
    )

    db_session.expire_all()
    saved = db_session.query(Booking).filter(Booking.id == created.id).one()

    assert saved.room_id == room.id
    assert saved.start_time == start
    assert saved.end_time == end
