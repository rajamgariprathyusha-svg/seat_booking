
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login
    response = client.post("/login", json={
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    })
    print("Login:", response.status_code)

    # Check booking history
    response = client.get("/my-bookings")

    print("Booking history:", response.status_code)
    print("Bookings:", response.get_json())
