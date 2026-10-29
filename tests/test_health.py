import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import app, get_db


@pytest.fixture
def client(tmp_path):
    db_path = tmp_path / "test_contacts.db"

    conn = sqlite3.connect(str(db_path))
    conn.execute(
        """
        CREATE TABLE contacts (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL,
            address TEXT DEFAULT '',
            note TEXT DEFAULT ''
        )
        """
    )
    conn.commit()
    conn.close()

    def override_get_db():
        db = sqlite3.connect(str(db_path))
        db.row_factory = sqlite3.Row
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_contacts(client):
    response = client.get("/contacts")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_contact(client):
    payload = {
        "name": "Test User",
        "phone": "13800000000",
        "email": "test@example.com",
        "address": "Ningbo",
        "note": "created by pytest",
    }

    response = client.post("/contacts", json=payload)

    assert response.status_code == 201

    data = response.json()
    assert data["name"] == payload["name"]
    assert data["phone"] == payload["phone"]
    assert data["email"] == payload["email"]
    assert data["address"] == payload["address"]
    assert data["note"] == payload["note"]
    assert "id" in data

def test_create_contact_with_blank_name(client):
    payload = {
        "name": "   ",
        "phone": "13800000000",
        "email": "test@example.com",
        "address": "Ningbo",
        "note": "test",
    }

    response = client.post("/contacts", json=payload)

    assert response.status_code == 422
    assert response.json()["detail"][0]["type"] == "value_error"

def test_create_contact_then_get_it(client):
    payload = {
        "name": "Integration Test",
        "phone": "13900000000",
        "email": "integration@example.com",
        "address": "Ningbo",
        "note": "integration test",
    }

    create_response = client.post("/contacts", json=payload)
    assert create_response.status_code == 201

    contact_id = create_response.json()["id"]

    get_response = client.get(f"/contacts/{contact_id}")
    assert get_response.status_code == 200
    assert get_response.json()["name"] == payload["name"]
    assert get_response.json()["email"] == payload["email"]

def test_update_contact(client):
    payload = {
        "name": "Before Update",
        "phone": "13800000000",
        "email": "before@example.com",
    }
    create_response = client.post("/contacts", json=payload)
    assert create_response.status_code == 201

    contact_id = create_response.json()["id"]
    updated_payload = {
        "name": "After Update",
        "phone": "13900000000",
        "email": "after@example.com",
        "address": "Ningbo",
        "note": "updated",
    }

    response = client.put(
        f"/contacts/{contact_id}",
        json=updated_payload,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "After Update"
    assert response.json()["email"] == "after@example.com"


def test_update_nonexistent_contact(client):
    payload = {
        "name": "Nobody",
        "phone": "13800000000",
        "email": "nobody@example.com",
    }

    response = client.put("/contacts/9999", json=payload)

    assert response.status_code == 404


def test_delete_contact(client):
    payload = {
        "name": "To Delete",
        "phone": "13800000000",
        "email": "delete@example.com",
    }
    create_response = client.post("/contacts", json=payload)
    assert create_response.status_code == 201

    contact_id = create_response.json()["id"]
    response = client.delete(f"/contacts/{contact_id}")

    assert response.status_code == 204
    assert client.get(f"/contacts/{contact_id}").status_code == 404


def test_delete_nonexistent_contact(client):
    response = client.delete("/contacts/9999")

    assert response.status_code == 404
