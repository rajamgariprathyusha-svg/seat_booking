
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.event import Event
from datetime import datetime, timezone
from sqlalchemy import func
from app.models.hold import Hold
from app.models.booking import Booking

event_bp = Blueprint("event", __name__)


@event_bp.route("/events", methods=["POST"])
@login_required
def create_event():

    if current_user.role != "organizer":
        return jsonify({"error": "Only organisers can create events"}), 403

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    capacity = data.get("capacity")

    if not name or capacity is None:
        return jsonify({"error": "Name and capacity are required"}), 400

    try:
        capacity = int(capacity)
        if capacity <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "Capacity must be a positive integer"}), 400

    event = Event(
        name=name,
        capacity=capacity,
        organizer_id=current_user.id
    )

    db.session.add(event)
    db.session.commit()

    return jsonify({
        "message": "Event created successfully",
        "event_id": event.id,
        "name": event.name,
        "capacity": event.capacity
    }), 201


@event_bp.route("/events", methods=["GET"])
def get_events():

    events = Event.query.order_by(Event.id.desc()).all()

    return jsonify([
        {
            "event_id": event.id,
            "name": event.name,
            "capacity": event.capacity
        }
        for event in events
    ]), 200


@event_bp.route("/events/<int:event_id>", methods=["GET"])
def get_event(event_id):

    event = db.session.get(Event, event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    return jsonify({
        "event_id": event.id,
        "name": event.name,
        "capacity": event.capacity
    }), 200
@event_bp.route("/events/<int:event_id>/availability", methods=["GET"])
def check_availability(event_id):

    event = db.session.get(Event, event_id)

    if not event:
        return jsonify({"error": "Event not found"}), 404

    now = datetime.now(timezone.utc)

    booked = db.session.scalar(
        db.select(func.coalesce(func.sum(Booking.seats), 0))
        .where(
            Booking.event_id == event_id,
            Booking.status == "confirmed"
        )
    )

    held = db.session.scalar(
        db.select(func.coalesce(func.sum(Hold.seats), 0))
        .where(
            Hold.event_id == event_id,
            Hold.status == "active",
            Hold.expires_at > now
        )
    )

    available = max(0, event.capacity - booked - held)

    return jsonify({
        "event_id": event.id,
        "event_name": event.name,
        "total_seats": event.capacity,
        "booked_seats": booked,
        "held_seats": held,
        "available_seats": available
    }), 200

