
from app import create_app

app = create_app()

with app.test_client() as client:

    # Register a new user
    register_data = {
        "username": "testuser",
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    }

    response = client.post("/register", json=register_data)

    print("Registration:", response.status_code)
    print(response.get_json())

    # Login
    login_data = {
        "email": "testuser@gmail.com",
        "password": "Test@12345"
    }

    response = client.post("/login", json=login_data)

    print("Login:", response.status_code)
    print(response.get_json())

    # Check logged-in user
    response = client.get("/me")

    print("Current user:", response.status_code)
    print(response.get_json())
