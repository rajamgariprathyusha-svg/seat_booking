
from datetime import datetime, timezone, timedelta
from sqlalchemy import func

from app import db
from app.models.event import Event
from app.models.hold import Hold
from app.models.booking import Booking


def create_seat_hold(event_id, user_id, seats=1):

    now = datetime.now(timezone.utc)

    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event not found")

    if seats < 1:
        raise ValueError("Seats must be at least one")

    booked_seats = db.session.scalar(
        db.select(func.coalesce(func.sum(Booking.seats), 0))
        .where(
            Booking.event_id == event_id,
            Booking.status == "confirmed"
        )
    )

    held_seats = db.session.scalar(
        db.select(func.coalesce(func.sum(Hold.seats), 0))
        .where(
            Hold.event_id == event_id,
            Hold.status == "active",
            Hold.expires_at > now
        )
    )

    available_seats = event.capacity - booked_seats - held_seats

    if seats > available_seats:
        raise ValueError("Not enough seats available")

    hold = Hold(
        user_id=user_id,
        event_id=event_id,
        seats=seats,
        status="active",
        expires_at=now + timedelta(minutes=5)
    )

    db.session.add(hold)
    db.session.flush()

    return hold

from app.models.idempotency import IdempotencyRecord


def confirm_seat_hold(hold_id, user_id, idempotency_key):

    if not idempotency_key:
        raise ValueError("Idempotency key is required")

    hold = db.session.execute(
        db.select(Hold)
        .where(Hold.id == hold_id)
        .with_for_update()
    ).scalar_one_or_none()

    if not hold or hold.user_id != user_id:
        raise ValueError("Hold not found")

    existing = db.session.execute(
        db.select(IdempotencyRecord).where(
            IdempotencyRecord.user_id == user_id,
            IdempotencyRecord.idempotency_key == idempotency_key
        )
    ).scalar_one_or_none()

    if existing:
        if existing.booking_id:
            booking = db.session.get(Booking, existing.booking_id)
            if booking:
                return booking
        raise ValueError("This request is already being processed")

    now = datetime.now(timezone.utc)

    if hold.status != "active":
        raise ValueError("Hold is not active")

    if hold.expires_at <= now:
        hold.status = "expired"
        db.session.flush()
        raise ValueError("Hold has expired")

    event = db.session.execute(
        db.select(Event)
        .where(Event.id == hold.event_id)
        .with_for_update()
    ).scalar_one()

    booking = Booking(
        user_id=user_id,
        event_id=event.id,
        hold_id=hold.id,
        seats=hold.seats,
        status="confirmed"
    )

    db.session.add(booking)
    db.session.flush()

    hold.status = "converted"

    record = IdempotencyRecord(
        user_id=user_id,
        idempotency_key=idempotency_key,
        booking_id=booking.id
    )

    db.session.add(record)
    db.session.flush()

    return booking

def expire_expired_holds():

    now = datetime.now(timezone.utc)

    expired_holds = db.session.execute(
        db.select(Hold)
        .where(
            Hold.status == "active",
            Hold.expires_at <= now
        )
        .with_for_update()
    ).scalars().all()

    count = 0

    for hold in expired_holds:
        hold.status = "expired"
        count += 1

    db.session.flush()

    return count
