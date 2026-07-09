import io
import uuid
import pytest
from app.core.config import settings


@pytest.fixture
def auth_header(client, registered_user):
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": registered_user["email"], "password": registered_user["password"]},
    )
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def other_user_header(client):
    payload = {
        "email": "other@example.com",
        "password": "securepass123",
        "full_name": "Other User",
    }
    client.post("/api/v1/auth/register", json=payload)
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )
    access_token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {access_token}"}


def test_upload_resume_success(client, auth_header):
    file_content = b"PDF dummy content"
    response = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("my_resume.pdf", io.BytesIO(file_content), "application/pdf")},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["filename"] == "my_resume.pdf"
    assert body["size_bytes"] == len(file_content)
    assert body["mime_type"] == "application/pdf"
    assert "id" in body


def test_upload_resume_invalid_extension(client, auth_header):
    file_content = b"text dummy content"
    response = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("my_resume.txt", io.BytesIO(file_content), "text/plain")},
    )
    assert response.status_code == 400
    assert "not allowed" in response.json()["detail"]


def test_upload_resume_exceeds_size(client, auth_header, monkeypatch):
    # Override max size to 0 so any upload size fails validation
    monkeypatch.setattr(settings, "max_upload_size_mb", 0)

    file_content = b"this file is too long!"
    response = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("my_resume.pdf", io.BytesIO(file_content), "application/pdf")},
    )
    assert response.status_code == 400
    assert "exceeds maximum limit" in response.json()["detail"]


def test_list_resumes(client, auth_header):
    # Upload one
    client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("resume1.pdf", io.BytesIO(b"content1"), "application/pdf")},
    )
    # Upload second
    client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("resume2.docx", io.BytesIO(b"content2"), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
    )

    response = client.get("/api/v1/resumes", headers=auth_header)
    assert response.status_code == 200
    body = response.json()
    assert len(body) >= 2
    filenames = [r["filename"] for r in body]
    assert "resume1.pdf" in filenames
    assert "resume2.docx" in filenames


def test_download_resume_success(client, auth_header):
    file_content = b"PDF dummy content"
    upload_res = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("my_resume.pdf", io.BytesIO(file_content), "application/pdf")},
    )
    resume_id = upload_res.json()["id"]

    response = client.get(f"/api/v1/resumes/{resume_id}/download", headers=auth_header)
    assert response.status_code == 200
    assert response.content == file_content


def test_download_resume_unauthorized(client, auth_header, other_user_header):
    upload_res = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("my_resume.pdf", io.BytesIO(b"content"), "application/pdf")},
    )
    resume_id = upload_res.json()["id"]

    # Try to download using other user's token
    response = client.get(f"/api/v1/resumes/{resume_id}/download", headers=other_user_header)
    assert response.status_code == 403


def test_rename_resume_success(client, auth_header):
    upload_res = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("old_name.pdf", io.BytesIO(b"content"), "application/pdf")},
    )
    resume_id = upload_res.json()["id"]

    rename_res = client.patch(
        f"/api/v1/resumes/{resume_id}",
        headers=auth_header,
        json={"filename": "new_name.pdf"},
    )
    assert rename_res.status_code == 200
    assert rename_res.json()["filename"] == "new_name.pdf"


def test_delete_resume_success(client, auth_header):
    upload_res = client.post(
        "/api/v1/resumes/upload",
        headers=auth_header,
        files={"file": ("to_delete.pdf", io.BytesIO(b"content"), "application/pdf")},
    )
    resume_id = upload_res.json()["id"]

    # Delete it
    delete_res = client.delete(f"/api/v1/resumes/{resume_id}", headers=auth_header)
    assert delete_res.status_code == 204

    # Try to get it
    get_res = client.get(f"/api/v1/resumes/{resume_id}/download", headers=auth_header)
    assert get_res.status_code == 404
