
from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from app import db
from app.services.waitlist_service import (
    join_waitlist,
    accept_offer,
    reject_offer
)
from app.models.waitlist import Waitlist

waitlist_bp = Blueprint("waitlist", __name__)


@waitlist_bp.route("/my-waitlist", methods=["GET"])
@login_required
def my_waitlist():

    entries = Waitlist.query.filter_by(
        user_id=current_user.id
    ).order_by(Waitlist.created_at.desc()).all()

    return jsonify([
        {
            "event_id": entry.event_id,
            "queue_position": entry.queue_position,
            "status": entry.status,
            "response_deadline": (
                entry.response_deadline.isoformat()
                if entry.response_deadline else None
            )
        }
        for entry in entries
    ]), 200



@waitlist_bp.route("/events/<int:event_id>/waitlist", methods=["POST"])
@login_required
def join_event_waitlist(event_id):

    try:
        entry = join_waitlist(event_id, current_user.id)
        db.session.commit()

        return jsonify({
            "message": "Successfully joined FairQueue",
            "queue_position": entry.queue_position,
            "status": entry.status
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to join the waiting list"
        }), 500
@waitlist_bp.route(
    "/events/<int:event_id>/waitlist/accept",
    methods=["POST"]
)
@login_required
def accept_waitlist_offer(event_id):

    try:
        booking = accept_offer(event_id, current_user.id)

        if booking is None:
            db.session.commit()
            return jsonify({
                "error": "Your offer has expired."
            }), 400

        db.session.commit()

        return jsonify({
            "message": "FairQueue offer accepted successfully!",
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
        return jsonify({
            "error": "Unable to accept the offer."
        }), 500
@waitlist_bp.route(
    "/events/<int:event_id>/waitlist/decline",
    methods=["POST"]
)
@login_required
def decline_waitlist_offer(event_id):

    try:
        entry = reject_offer(event_id, current_user.id)
        db.session.commit()

        return jsonify({
            "message": "FairQueue offer declined successfully.",
            "event_id": entry.event_id,
            "status": entry.status
        }), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to decline the offer."
        }), 500