
from app import db
from app.models.event import Event
from app.models.waitlist import Waitlist
from datetime import datetime, timezone, timedelta
from app.models.hold import Hold
from app.models.booking import Booking


def join_waitlist(event_id, user_id):

    now = datetime.now(timezone.utc)

    # Lock the event while checking availability.
    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    # Prevent duplicate waiting-list entries.
    existing = db.session.execute(
        db.select(Waitlist).where(
            Waitlist.event_id == event_id,
            Waitlist.user_id == user_id
        )
    ).scalar_one_or_none()

    if existing:
        return existing

    # Count confirmed bookings.
    booked_seats = db.session.scalar(
        db.select(db.func.coalesce(db.func.sum(Booking.seats), 0))
        .where(
            Booking.event_id == event_id,
            Booking.status == "confirmed"
        )
    )

    # Count active, unexpired holds.
    held_seats = db.session.scalar(
        db.select(db.func.coalesce(db.func.sum(Hold.seats), 0))
        .where(
            Hold.event_id == event_id,
            Hold.status == "active",
            Hold.expires_at > now
        )
    )

    available_seats = event.capacity - booked_seats - held_seats

    if available_seats > 0:
        raise ValueError(
            "Seats are still available. Please book directly."
        )

    # Assign the next queue number.
    last_position = db.session.scalar(
        db.select(db.func.max(Waitlist.queue_position))
        .where(Waitlist.event_id == event_id)
    )

    entry = Waitlist(
        event_id=event_id,
        user_id=user_id,
        queue_position=(last_position or 0) + 1,
        status="waiting"
    )

    db.session.add(entry)
    db.session.flush()

    return entry


def promote_next_user(event_id, offer_minutes=5):

    now = datetime.now(timezone.utc)

    # Lock the event to prevent simultaneous seat allocation.
    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    # Count confirmed booking seats.
    booked_seats = db.session.scalar(
        db.select(db.func.coalesce(db.func.sum(Booking.seats), 0))
        .where(
            Booking.event_id == event_id,
            Booking.status == "confirmed"
        )
    )

    # Count active, unexpired hold seats.
    held_seats = db.session.scalar(
        db.select(db.func.coalesce(db.func.sum(Hold.seats), 0))
        .where(
            Hold.event_id == event_id,
            Hold.status == "active",
            Hold.expires_at > now
        )
    )

    available_seats = event.capacity - booked_seats - held_seats

    if available_seats <= 0:
        return None

    # Find the first waiting user.
    next_user = db.session.execute(
        db.select(Waitlist)
        .where(
            Waitlist.event_id == event_id,
            Waitlist.status == "waiting"
        )
        .order_by(Waitlist.queue_position.asc())
        .limit(1)
        .with_for_update()
    ).scalar_one_or_none()

    if next_user is None:
        return None

    # Create a temporary hold for one seat.
    hold = Hold(
        user_id=next_user.user_id,
        event_id=event_id,
        seats=1,
        status="active",
        expires_at=now + timedelta(minutes=offer_minutes)
    )

    db.session.add(hold)
    db.session.flush()

    # Link the offer to its temporary hold.
    next_user.status = "offered"
    next_user.promoted_at = now
    next_user.response_deadline = hold.expires_at
    next_user.offer_hold_id = hold.id

    db.session.flush()

    return next_user

def accept_offer(event_id, user_id):

    now = datetime.now(timezone.utc)

    # Lock the event before changing its booking status.
    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    # Find this user's offer.
    entry = db.session.execute(
        db.select(Waitlist)
        .where(
            Waitlist.event_id == event_id,
            Waitlist.user_id == user_id
        )
        .with_for_update()
    ).scalar_one_or_none()

    if entry is None:
        raise ValueError("No waiting-list entry found.")

    # Prevent accepting an offer more than once.
    if entry.status == "accepted":
        existing_booking = db.session.execute(
            db.select(Booking).where(
                Booking.hold_id == entry.offer_hold_id
            )
        ).scalar_one_or_none()

        return existing_booking

    if entry.status != "offered":
        raise ValueError("No active offer is available.")

    # Check the linked temporary hold.
    hold = db.session.execute(
        db.select(Hold)
        .where(Hold.id == entry.offer_hold_id)
        .with_for_update()
    ).scalar_one_or_none()

    if hold is None:
        raise ValueError("Offer hold does not exist.")

    # Check the deadline and hold expiry.
    
    if (
        entry.response_deadline is None
        or entry.response_deadline <= now
        or hold.expires_at <= now
        or hold.status != "active"
    ):
        entry.status = "expired"

        if hold.status == "active":
            hold.status = "expired"

        db.session.flush()
        promote_next_user(event_id)
        return None


    # Convert the temporary hold into a confirmed booking.
    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        hold_id=hold.id,
        seats=hold.seats,
        status="confirmed"
    )

    db.session.add(booking)

    hold.status = "converted"
    entry.status = "accepted"

    db.session.flush()

    return booking


def reject_offer(event_id, user_id):

    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    entry = db.session.execute(
        db.select(Waitlist)
        .where(
            Waitlist.event_id == event_id,
            Waitlist.user_id == user_id
        )
        .with_for_update()
    ).scalar_one_or_none()

    if entry is None or entry.status != "offered":
        raise ValueError("No active offer found.")

    hold = db.session.execute(
        db.select(Hold)
        .where(Hold.id == entry.offer_hold_id)
        .with_for_update()
    ).scalar_one_or_none()

    if hold and hold.status == "active":
        hold.status = "released"

    entry.status = "declined"

    db.session.flush()
    promote_next_user(event_id)


    return entry

def process_expired_offers(event_id):

    now = datetime.now(timezone.utc)

    # Lock the event during expiry processing.
    event = db.session.execute(
        db.select(Event)
        .where(Event.id == event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    # Find offers whose deadlines have passed.
    expired_entries = db.session.execute(
        db.select(Waitlist)
        .where(
            Waitlist.event_id == event_id,
            Waitlist.status == "offered",
            Waitlist.response_deadline <= now
        )
        .order_by(Waitlist.queue_position.asc())
        .with_for_update()
    ).scalars().all()

    expired_count = 0

    for entry in expired_entries:

        # Release the temporary seat hold.
        hold = db.session.execute(
            db.select(Hold)
            .where(Hold.id == entry.offer_hold_id)
            .with_for_update()
        ).scalar_one_or_none()

        if hold and hold.status == "active":
            hold.status = "expired"

        entry.status = "expired"
        expired_count += 1

    db.session.flush()

    # Offer the next available seat to the next waiting user.
    next_offer = promote_next_user(event_id)

    return {
        "expired_offers": expired_count,
        "next_user": next_offer.user_id if next_offer else None
    }

def cancel_booking_and_promote(booking_id, user_id):

    # First check that this booking belongs to the logged-in user.
    booking_reference = db.session.execute(
        db.select(Booking).where(
            Booking.id == booking_id,
            Booking.user_id == user_id
        )
    ).scalar_one_or_none()

    if booking_reference is None:
        raise ValueError("Booking not found.")

    # Lock the event before changing its seat availability.
    event = db.session.execute(
        db.select(Event)
        .where(Event.id == booking_reference.event_id)
        .with_for_update()
    ).scalar_one_or_none()

    if event is None:
        raise ValueError("Event does not exist.")

    # Lock and recheck the booking.
    booking = db.session.execute(
        db.select(Booking)
        .where(
            Booking.id == booking_id,
            Booking.user_id == user_id
        )
        .with_for_update()
    ).scalar_one_or_none()

    if booking is None or booking.status != "confirmed":
        raise ValueError("Booking is not available for cancellation.")

    # Cancel the booking.
    booking.status = "cancelled"
    db.session.flush()

    # Promote the next waiting user if a seat is available.
    next_offer = promote_next_user(event.id)

    return {
        "message": "Booking cancelled successfully.",
        "promoted_user": next_offer.user_id if next_offer else None
    }

def expire_all_waitlist_offers():

    now = datetime.now(timezone.utc)

    # Find events that have expired offers.
    event_ids = db.session.scalars(
        db.select(Waitlist.event_id)
        .where(
            Waitlist.status == "offered",
            Waitlist.response_deadline <= now
        )
        .distinct()
    ).all()

    results = []

    for event_id in event_ids:
        result = process_expired_offers(event_id)
        results.append({
            "event_id": event_id,
            **result
        })

    return results
