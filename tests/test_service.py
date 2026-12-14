"""Доменные тесты book_room без базы данных."""

from datetime import datetime

import pytest

from app.models import Booking
from app.service import book_room


@pytest.mark.unit
def test_book_room_success(room, fake_rooms, fake_bookings):
    start = datetime(2027, 3, 16, 10, 0)
    end = datetime(2027, 3, 16, 11, 0)

    booking = book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)

    assert len(fake_bookings.added) == 1
    assert fake_bookings.added[0] is booking
    assert booking.room_id == room.id
    assert booking.organizer == "Анна"
    assert booking.start_time == start
    assert booking.end_time == end


@pytest.mark.unit
def test_book_room_unknown_room(fake_rooms, fake_bookings):
    before = list(fake_bookings.added)

    with pytest.raises(LookupError):
        book_room(
            999,
            "Анна",
            datetime(2027, 3, 16, 10, 0),
            datetime(2027, 3, 16, 11, 0),
            fake_rooms,
            fake_bookings,
        )

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start", "end"),
    [
        (datetime(2027, 3, 16, 10, 0), datetime(2027, 3, 16, 10, 0)),
        (datetime(2027, 3, 16, 11, 0), datetime(2027, 3, 16, 10, 0)),
    ],
)
def test_book_room_invalid_interval(room, fake_rooms, fake_bookings, start, end):
    before = list(fake_bookings.added)

    with pytest.raises(ValueError):
        book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)

    assert fake_bookings.added == before


@pytest.mark.unit
@pytest.mark.parametrize(
    ("start_hm", "end_hm", "should_succeed"),
    [
        ((9, 0), (10, 0), True),
        ((11, 0), (12, 0), True),
        ((9, 30), (10, 30), False),
        ((10, 30), (11, 30), False),
        ((10, 0), (11, 0), False),
        ((9, 0), (12, 0), False),
        ((10, 15), (10, 45), False),
    ],
)
def test_book_room_interval_boundaries(
    room, fake_rooms, fake_bookings, start_hm, end_hm, should_succeed
):
    existing = Booking(
        id=1,
        room_id=room.id,
        organizer="Иван",
        start_time=datetime(2027, 3, 16, 10, 0),
        end_time=datetime(2027, 3, 16, 11, 0),
    )
    fake_bookings.added.append(existing)
    before = list(fake_bookings.added)

    start = datetime(2027, 3, 16, *start_hm)
    end = datetime(2027, 3, 16, *end_hm)

    if should_succeed:
        booking = book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)
        assert len(fake_bookings.added) == 2
        assert fake_bookings.added[-1] is booking
        assert booking.start_time == start
        assert booking.end_time == end
    else:
        with pytest.raises(ValueError):
            book_room(room.id, "Анна", start, end, fake_rooms, fake_bookings)
        assert fake_bookings.added == before
