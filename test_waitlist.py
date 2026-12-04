
from app import create_app

app = create_app()

with app.test_client() as client:

    # Login as waiting-list user
    response = client.post("/login", json={
        "email": "waituser@gmail.com",
        "password": "Wait@12345"
    })
    print("Login:", response.status_code)

    # Join FairQueue
    response = client.post("/events/1/waitlist")
    print("Join FairQueue:", response.status_code)
    print(response.get_json())

    # Check waiting list
    response = client.get("/my-waitlist")
    print("My Waitlist:", response.status_code)
    print(response.get_json())

