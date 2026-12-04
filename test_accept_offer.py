
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as promoted user
    response = client.post("/login", json={
        "email": "waituser@gmail.com",
        "password": "Wait@12345"
    })
    print("Login:", response.status_code)

    # Accept FairQueue offer
    response = client.post("/events/1/offer/accept")

    print("Accept Offer:", response.status_code)
    print(response.get_json())

    # Check booking history
    response = client.get("/my-bookings")

    print("My Bookings:", response.status_code)
    print(response.get_json())

    # Check updated waitlist
    response = client.get("/my-waitlist")

    print("My Waitlist:", response.status_code)
    print(response.get_json())

    # Check availability
    response = client.get("/events/1/availability")

    print("Availability:", response.get_json())
