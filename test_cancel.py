
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login
    response = client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })

    print("Login:", response.status_code)

    # Cancel booking ID 1
    response = client.post("/bookings/1/cancel")

    print("Cancellation:", response.status_code)
    print("Response:", response.get_json())

    # Check booking history
    response = client.get("/my-bookings")

    print("Updated bookings:", response.get_json())

    # Check availability
    response = client.get("/events/1/availability")

    print("Updated availability:", response.get_json())
