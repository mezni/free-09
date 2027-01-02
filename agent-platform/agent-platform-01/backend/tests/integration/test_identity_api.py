"""Integration tests for the Identity API endpoints."""


def test_register_and_login(client, test_user_data):
    """A registered user can log in with the same credentials."""
    register = client.post("/identity/register", json=test_user_data)
    assert register.status_code == 200
    registered_user = register.json()
    assert registered_user["email"] == test_user_data["email"]

    login = client.post("/identity/login", json=test_user_data)
    assert login.status_code == 200
    assert login.json() == registered_user


def test_register_duplicate_email(client, test_user_data):
    """Registering the same email twice returns 409."""
    assert client.post("/identity/register", json=test_user_data).status_code == 200

    duplicate = client.post("/identity/register", json=test_user_data)
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "Email already registered"


def test_login_invalid_password(client, test_user_data):
    """Logging in with a wrong password returns 401."""
    assert client.post("/identity/register", json=test_user_data).status_code == 200

    response = client.post(
        "/identity/login",
        json={**test_user_data, "password": "wrong_password"},
    )
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"


def test_login_unknown_user(client, test_user_data):
    """Logging in with an unknown email returns 401."""
    response = client.post("/identity/login", json=test_user_data)
    assert response.status_code == 401
