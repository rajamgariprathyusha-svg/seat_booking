
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

from app import db
from app.services.booking_service import create_seat_hold, confirm_seat_hold

booking_api_bp = Blueprint("booking_api", __name__)


@booking_api_bp.route("/events/<int:event_id>/hold", methods=["POST"])
@login_required
def create_hold_route(event_id):

    data = request.get_json(silent=True) or {}

    try:
        seats = int(data.get("seats", 1))

        hold = create_seat_hold(
            event_id,
            current_user.id,
            seats
        )

        db.session.commit()

        return jsonify({
            "message": "Seats held successfully",
            "hold_id": hold.id,
            "seats": hold.seats,
            "expires_at": hold.expires_at.isoformat()
        }), 201

    except (ValueError, TypeError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to hold seats"}), 500
@booking_api_bp.route("/holds/<int:hold_id>/confirm", methods=["POST"])
@login_required
def confirm_booking_route(hold_id):

    idempotency_key = request.headers.get("Idempotency-Key")

    try:
        booking = confirm_seat_hold(
            hold_id,
            current_user.id,
            idempotency_key
        )

        db.session.commit()

        return jsonify({
            "message": "Booking confirmed successfully",
            "booking_id": booking.id,
            "event_id": booking.event_id,
            "seats": booking.seats,
            "status": booking.status
        }), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to confirm booking"}), 500

from app.models.booking import Booking
from app.models.event import Event

@booking_api_bp.route("/my-bookings", methods=["GET"])
@login_required
def my_bookings():

    bookings = db.session.query(
        Booking,
        Event.name.label("event_name")
    ).join(
        Event,
        Booking.event_id == Event.id
    ).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.id.desc()
    ).all()

    return jsonify([
        {
            "booking_id": booking.id,
            "event_id": booking.event_id,
            "event_name": event_name,
            "seats": booking.seats,
            "status": booking.status,
            "created_at": booking.created_at.isoformat()
        }
        for booking, event_name in bookings
    ]), 200