# SeatSecure – Smart Event Seat Booking System

## About the Project
SeatSecure is a Flask-based event seat booking application designed to provide secure seat reservations and fair allocation of cancelled seats through an automated waiting-list system called FairQueue.

## Key Features
- User registration and login
- Secure password hashing
- Role-based organizer access
- Event creation and management
- Real-time seat availability
- Temporary seat reservation (seat holds)
- Booking confirmation and cancellation
- FairQueue waiting-list management
- Automatic promotion of waiting users
- Offer acceptance and rejection
- Offer expiry handling
- User booking dashboard

## Technologies Used
- Python
- Flask
- Flask-SQLAlchemy
- PostgreSQL
- Flask-Login
- HTML
- CSS
- JavaScript

## Project Structure
- `app/models/` – Database models
- `app/routes/` – Application routes
- `app/services/` – Business logic
- `templates/` – HTML pages
- `static/` – CSS and JavaScript
- `migrations/` – Database migrations
- `run.py` – Application entry point

## How to Run

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   `python -m pip install -r requirements.txt`

4. Configure your database and environment variables.
5. Run database migrations if required.
6. Start the application:

   `python run.py`

7. Open `http://127.0.0.1:5000` in your browser.

## Project Status
Core booking and FairQueue workflows have been implemented and functionally tested. Deployment and additional production-readiness checks remain.

## Author
Prathyusha Rajamgari