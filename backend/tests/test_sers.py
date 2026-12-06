"""Tests for registration, login, role-based access and user management.

Utility:
    Verifies the user module end to end through the HTTP API: validation,
    authentication, authorization (401 vs 403), admin-only operations and the
    safety rules (no self-demotion, deactivated users lose access).
"""

import uuid

from app.models.user import Role
from tests.conftest import auth_header, make_user


# ---------- registration ----------

def test_register_creates_patient(client):
    r = client.post(
        "/auth/register",
        json={"email": "p@test.com", "full_name": "Pat Ient", "password": "Password123!"},
    )
    assert r.status_code == 201
    assert r.json()["role"] == "PATIENT"
    assert "hashed_password" not in r.json()
    assert "password" not in r.json()


def test_register_cannot_choose_role(client):
    r = client.post(
        "/auth/register",
        json={
            "email": "x@test.com",
            "full_name": "Evil User",
            "password": "Password123!",
            "role": "ADMIN",
        },
    )
    assert r.status_code == 201
    assert r.json()["role"] == "PATIENT"


def test_register_duplicate_email(client):
    body = {"email": "d@test.com", "full_name": "Dup User", "password": "Password123!"}
    assert client.post("/auth/register", json=body).status_code == 201
    assert client.post("/auth/register", json=body).status_code == 409


def test_register_short_password(client):
    r = client.post(
        "/auth/register",
        json={"email": "s@test.com", "full_name": "Short Pw", "password": "short"},
    )
    assert r.status_code == 422


def test_register_invalid_email(client):
    r = client.post(
        "/auth/register",
        json={"email": "not-an-email", "full_name": "Bad Mail", "password": "Password123!"},
    )
    assert r.status_code == 422


# ---------- login / token ----------

def test_login_success_returns_token(client, db):
    make_user(db, "ok@test.com", Role.PATIENT)
    r = client.post(
        "/auth/login", data={"username": "ok@test.com", "password": "Password123!"}
    )
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"
    assert r.json()["access_token"]


def test_login_wrong_password(client, db):
    make_user(db, "u@test.com", Role.PATIENT)
    r = client.post("/auth/login", data={"username": "u@test.com", "password": "wrong"})
    assert r.status_code == 401


def test_login_unknown_user(client):
    r = client.post("/auth/login", data={"username": "no@test.com", "password": "x"})
    assert r.status_code == 401


def test_me_requires_token(client):
    assert client.get("/users/me").status_code == 401


def test_me_returns_current_user(client, db):
    make_user(db, "me@test.com", Role.RECEPTIONIST)
    r = client.get("/users/me", headers=auth_header(client, "me@test.com"))
    assert r.status_code == 200
    assert r.json()["email"] == "me@test.com"
    uuid.UUID(r.json()["id"])  # id is a valid UUID


def test_invalid_token_rejected(client):
    r = client.get("/users/me", headers={"Authorization": "Bearer garbage"})
    assert r.status_code == 401


# ---------- authorization ----------

def test_non_admin_cannot_list_users(client, db):
    make_user(db, "pat@test.com", Role.PATIENT)
    r = client.get("/users", headers=auth_header(client, "pat@test.com"))
    assert r.status_code == 403


def test_non_admin_cannot_create_user(client, db):
    make_user(db, "rec@test.com", Role.RECEPTIONIST)
    r = client.post(
        "/users",
        headers=auth_header(client, "rec@test.com"),
        json={
            "email": "n@test.com",
            "full_name": "New Staff",
            "password": "Password123!",
            "role": "MEDICAL_STAFF",
        },
    )
    assert r.status_code == 403


def test_list_users_requires_authentication(client):
    assert client.get("/users").status_code == 401


# ---------- admin management ----------

def test_admin_creates_and_lists_users(client, admin_headers):
    r = client.post(
        "/users",
        headers=admin_headers,
        json={
            "email": "doc@test.com",
            "full_name": "Doc Tor",
            "password": "Password123!",
            "role": "MEDICAL_STAFF",
        },
    )
    assert r.status_code == 201
    assert r.json()["role"] == "MEDICAL_STAFF"

    r = client.get("/users?page=1&size=10", headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["total"] == 2


def test_admin_create_duplicate_email(client, admin_headers):
    body = {
        "email": "dup@test.com",
        "full_name": "Dup Staff",
        "password": "Password123!",
        "role": "RECEPTIONIST",
    }
    assert client.post("/users", headers=admin_headers, json=body).status_code == 201
    assert client.post("/users", headers=admin_headers, json=body).status_code == 409


def test_pagination_limits(client, admin_headers):
    r = client.get("/users?size=1000", headers=admin_headers)
    assert r.status_code == 422


def test_admin_deactivates_user_and_login_fails(client, db, admin_headers):
    user = make_user(db, "t@test.com", Role.PATIENT)
    r = client.patch(
        f"/users/{user.id}", headers=admin_headers, json={"is_active": False}
    )
    assert r.status_code == 200
    r = client.post(
        "/auth/login", data={"username": "t@test.com", "password": "Password123!"}
    )
    assert r.status_code == 401


def test_deactivated_user_token_stops_working(client, db, admin_headers):
    user = make_user(db, "tok@test.com", Role.PATIENT)
    headers = auth_header(client, "tok@test.com")
    client.patch(f"/users/{user.id}", headers=admin_headers, json={"is_active": False})
    assert client.get("/users/me", headers=headers).status_code == 401


def test_admin_changes_role(client, db, admin_headers):
    user = make_user(db, "role@test.com", Role.PATIENT)
    r = client.patch(
        f"/users/{user.id}", headers=admin_headers, json={"role": "RECEPTIONIST"}
    )
    assert r.status_code == 200
    assert r.json()["role"] == "RECEPTIONIST"


def test_admin_cannot_demote_self(client, db):
    admin = make_user(db, "self-admin@test.com", Role.ADMIN)
    headers = auth_header(client, "self-admin@test.com")
    r = client.patch(f"/users/{admin.id}", headers=headers, json={"role": "PATIENT"})
    assert r.status_code == 400


def test_admin_cannot_deactivate_self(client, db):
    admin = make_user(db, "self2-admin@test.com", Role.ADMIN)
    headers = auth_header(client, "self2-admin@test.com")
    r = client.patch(f"/users/{admin.id}", headers=headers, json={"is_active": False})
    assert r.status_code == 400


def test_patch_unknown_user_404(client, admin_headers):
    r = client.patch(
        f"/users/{uuid.uuid4()}", headers=admin_headers, json={"full_name": "Ghost"}
    )
    assert r.status_code == 404


def test_patch_invalid_uuid_422(client, admin_headers):
    r = client.patch("/users/123", headers=admin_headers, json={"full_name": "Ghost"})
    assert r.status_code == 422