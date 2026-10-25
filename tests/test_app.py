import pytest
import sqlite3
import tempfile
import os

from app import app


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp()

    app.config["TESTING"] = True
    app.config["DATABASE"] = db_path

    connection = sqlite3.connect(db_path)

    connection.execute("""
        CREATE TABLE support_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            problem TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    with app.test_client() as client:
        yield client

    os.close(db_fd)
    os.unlink(db_path)


def test_homepage_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b"Company Employee Support Portal" in response.data


def test_submit_support_request(client):
    response = client.post(
        "/submit",
        data={
            "name": "Test Employee",
            "category": "Account Access",
            "problem": "Unable to log in"
        }
    )

    assert response.status_code == 200
    assert b"Support Request Received" in response.data
    assert b"Test Employee" in response.data

    connection = sqlite3.connect(app.config["DATABASE"])

    saved_request = connection.execute(
        "SELECT name, category, problem FROM support_requests"
    ).fetchone()

    connection.close()

    assert saved_request == (
        "Test Employee",
        "Account Access",
        "Unable to log in"
    )
