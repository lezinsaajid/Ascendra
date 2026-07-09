import pytest


@pytest.fixture
def auth_header(client, registered_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    return {"Authorization": f"Bearer {login_response.json()['access_token']}"}


@pytest.fixture
def sample_application(client, auth_header):
    response = client.post(
        "/api/v1/applications",
        headers=auth_header,
        json={
            "company": "Acme Corp",
            "title": "Software Engineer",
            "status": "wishlist",
            "priority": "high",
            "source": "linkedin",
            "tags": ["remote", "python"],
        },
    )
    assert response.status_code == 201
    return response.json()


def test_create_application_success(client, auth_header):
    response = client.post(
        "/api/v1/applications",
        headers=auth_header,
        json={"company": "TechCo", "title": "Backend Engineer"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["company"] == "TechCo"
    assert body["title"] == "Backend Engineer"
    assert body["status"] == "wishlist"
    assert body["priority"] == "medium"
    assert body["source"] == "other"
    assert "id" in body


def test_create_application_with_tags(client, auth_header, sample_application):
    assert len(sample_application["tags"]) == 2
    tags = [t["tag"] for t in sample_application["tags"]]
    assert "remote" in tags
    assert "python" in tags


def test_create_application_invalid_status(client, auth_header):
    response = client.post(
        "/api/v1/applications",
        headers=auth_header,
        json={"company": "TechCo", "title": "Engineer", "status": "invalid_status"},
    )
    assert response.status_code == 400
    assert "Invalid status" in response.json()["detail"]


def test_list_applications(client, auth_header, sample_application):
    response = client.get("/api/v1/applications", headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 1
    assert len(body["items"]) >= 1


def test_search_applications(client, auth_header, sample_application):
    # Search by company name
    response = client.get(
        "/api/v1/applications?search=Acme", headers=auth_header
    )
    assert response.status_code == 200
    items = response.json()["items"]
    assert any(a["company"] == "Acme Corp" for a in items)


def test_filter_by_status(client, auth_header, sample_application):
    response = client.get(
        "/api/v1/applications?status=wishlist", headers=auth_header
    )
    assert response.status_code == 200
    items = response.json()["items"]
    assert all(a["status"] == "wishlist" for a in items)


def test_get_application(client, auth_header, sample_application):
    app_id = sample_application["id"]
    response = client.get(f"/api/v1/applications/{app_id}", headers=auth_header)
    assert response.status_code == 200
    assert response.json()["id"] == app_id


def test_update_application_status(client, auth_header, sample_application):
    app_id = sample_application["id"]
    response = client.patch(
        f"/api/v1/applications/{app_id}",
        headers=auth_header,
        json={"status": "applied"},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "applied"


def test_update_application_tags(client, auth_header, sample_application):
    app_id = sample_application["id"]
    response = client.patch(
        f"/api/v1/applications/{app_id}",
        headers=auth_header,
        json={"tags": ["backend", "golang"]},
    )
    assert response.status_code == 200
    tags = [t["tag"] for t in response.json()["tags"]]
    assert "backend" in tags
    assert "golang" in tags
    assert "remote" not in tags  # old tags gone


def test_delete_application(client, auth_header, sample_application):
    app_id = sample_application["id"]
    delete_res = client.delete(f"/api/v1/applications/{app_id}", headers=auth_header)
    assert delete_res.status_code == 204

    # Confirm soft-deleted (not visible)
    get_res = client.get(f"/api/v1/applications/{app_id}", headers=auth_header)
    assert get_res.status_code == 404


def test_activity_log_on_create(client, auth_header, sample_application):
    app_id = sample_application["id"]
    response = client.get(f"/api/v1/applications/{app_id}/activity", headers=auth_header)
    assert response.status_code == 200
    logs = response.json()
    assert any(log["activity_type"] == "application_created" for log in logs)


def test_activity_log_on_status_update(client, auth_header, sample_application):
    app_id = sample_application["id"]
    client.patch(
        f"/api/v1/applications/{app_id}",
        headers=auth_header,
        json={"status": "interview"},
    )
    response = client.get(f"/api/v1/applications/{app_id}/activity", headers=auth_header)
    logs = response.json()
    assert any(log["activity_type"] == "application_updated" for log in logs)


def test_unauthorized_access(client):
    response = client.get("/api/v1/applications")
    assert response.status_code == 401
