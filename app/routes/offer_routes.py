
from flask import Blueprint, jsonify
from flask_login import login_required, current_user

from app import db
from app.services.waitlist_service import (
    accept_offer,
    reject_offer
)

offer_bp = Blueprint("offer", __name__)


@offer_bp.route(
    "/events/<int:event_id>/offer/accept",
    methods=["POST"]
)
@login_required
def accept_event_offer(event_id):

    try:
        booking = accept_offer(event_id, current_user.id)

        if booking is None:
            db.session.commit()
            return jsonify({
                "message": "Your offer has expired."
            }), 410

        db.session.commit()

        return jsonify({
            "message": "Offer accepted successfully!",
            "booking_id": booking.id,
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


@offer_bp.route(
    "/events/<int:event_id>/offer/reject",
    methods=["POST"]
)
@login_required
def reject_event_offer(event_id):

    try:
        entry = reject_offer(event_id, current_user.id)
        db.session.commit()

        return jsonify({
            "message": "Offer rejected successfully.",
            "status": entry.status
        }), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Unable to reject the offer."
        }), 500
