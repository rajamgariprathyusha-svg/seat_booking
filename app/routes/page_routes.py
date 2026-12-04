
from flask import Blueprint, render_template

page_bp = Blueprint("pages", __name__)


# Home page
@page_bp.route("/")
def home_page():
    return render_template("index.html")


# Login page
@page_bp.route("/login-page")
def login_page():
    return render_template("login.html")


# Registration page
@page_bp.route("/register-page")
def register_page():
    return render_template("register.html")


# Events page - support both URLs
@page_bp.route("/browse")
@page_bp.route("/events-page")
def events_page():
    return render_template("events.html")


# User dashboard
@page_bp.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

@page_bp.route("/seat-selection")
def seat_selection_page():
    return render_template("seat_selection.html")