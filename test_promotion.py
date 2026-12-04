
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as organiser / booking owner
    response = client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })
    print("Organiser login:", response.status_code)

    # Cancel booking ID 3
    response = client.post("/bookings/3/cancel")
    print("Cancellation:", response.status_code)
    print(response.get_json())

    # Logout organiser
    client.post("/logout")

    # Login as waiting-list user
    response = client.post("/login", json={
        "email": "waituser@gmail.com",
        "password": "Wait@12345"
    })
    print("Waitlist user login:", response.status_code)

    # Check FairQueue
    response = client.get("/my-waitlist")
    print("Updated FairQueue:", response.status_code)
    print(response.get_json())

    # Check availability
    response = client.get("/events/1/availability")
    print("Availability:", response.get_json())
