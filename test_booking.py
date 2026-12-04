
from app import create_app

app = create_app()

with app.test_client() as client:

    # 1. Login
    response = client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })

    print("Login:", response.status_code)

    # 2. Get all events
    response = client.get("/events")
    events = response.get_json()

    print("Events:", events)

    # 3. Get the first event ID
    event_id = events[0]["event_id"]
    # 4. Check seat availability
    response = client.get(
        f"/events/{event_id}/availability"
    )

    print("Availability:", response.get_json())

    # 5. Create a temporary seat hold
    response = client.post(
        f"/events/{event_id}/hold",
        json={"seats": 2}
    )

    print("Seat Hold:", response.status_code)
    print(response.get_json())

    hold_id = response.get_json()["hold_id"]

    # 6. Confirm booking
    response = client.post(
        f"/holds/{hold_id}/confirm",
        headers={"Idempotency-Key": "booking-test-001"}
    )

    print("Booking Confirmation:", response.status_code)
    print(response.get_json())

    # 7. Check my bookings
    response = client.get("/my-bookings")

    print("My Bookings:", response.status_code)
    print(response.get_json())
