from app.core.config import settings


def test_register_success(client, registered_user):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "another@example.com",
            "password": "securepass123",
            "full_name": "Another User",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "another@example.com"
    assert body["full_name"] == "Another User"
    assert "password" not in body
    assert "id" in body


def test_register_duplicate_email(client, registered_user):
    response = client.post("/api/v1/auth/register", json=registered_user)
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"


def test_register_invalid_password(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "short@example.com", "password": "short"},
    )
    assert response.status_code == 422


def test_login_success(client, registered_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["email"] == registered_user["email"]
    assert settings.refresh_token_cookie_name in response.cookies


def test_login_invalid_credentials(client, registered_user):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_me_with_valid_token(client, registered_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    access_token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


def test_me_without_token(client):
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_refresh_with_cookie(client, registered_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    refresh_cookie = login_response.cookies.get(settings.refresh_token_cookie_name)
    assert refresh_cookie

    client.cookies.set(settings.refresh_token_cookie_name, refresh_cookie)
    refresh_response = client.post("/api/v1/auth/refresh")
    assert refresh_response.status_code == 200
    body = refresh_response.json()
    assert body["access_token"]
    assert body["user"]["email"] == registered_user["email"]
    assert refresh_response.cookies.get(settings.refresh_token_cookie_name)


def test_refresh_without_cookie(client):
    response = client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


def test_refresh_with_invalid_cookie(client):
    client.cookies.set(settings.refresh_token_cookie_name, "invalid-token")
    response = client.post("/api/v1/auth/refresh")
    assert response.status_code == 401


def test_logout_success(client, registered_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    refresh_cookie = login_response.cookies.get(settings.refresh_token_cookie_name)
    assert refresh_cookie

    client.cookies.set(settings.refresh_token_cookie_name, refresh_cookie)
    logout_response = client.post("/api/v1/auth/logout")
    assert logout_response.status_code == 204

    # Try to refresh with the old cookie - should fail since it was revoked
    refresh_response = client.post("/api/v1/auth/refresh")
    assert refresh_response.status_code == 401

