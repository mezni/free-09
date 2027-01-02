"""Security tests for the Identity service."""

import sqlite3

import pytest

from api.modules.identity.repo import UserRepository
from api.modules.identity.service import IdentityService, password_hash


def test_no_password_in_response(client, test_user_data):
    """Test that password hash is never returned in API responses."""
    response = client.post("/identity/register", json=test_user_data)
    assert response.status_code == 200
    data = response.json()
    # Should not contain password_hash
    assert "password_hash" not in data
    assert "password" not in data
    assert data["email"] == test_user_data["email"]


@pytest.mark.asyncio
async def test_password_minimum_security(async_db_session):
    """Test that password hashing uses recommended security."""
    service = IdentityService(UserRepository(async_db_session))

    user = await service.register("test@example.com", "password123")

    assert user.password_hash != "password123"
    assert len(user.password_hash) > 20
    assert password_hash.verify("password123", user.password_hash)
    assert not password_hash.verify("wrong_password", user.password_hash)


def test_password_never_stored_in_clear(client, test_user_data, db_file):
    """Test that passwords are never stored in clear text."""
    response = client.post("/identity/register", json=test_user_data)
    assert response.status_code == 200

    with sqlite3.connect(db_file) as conn:
        row = conn.execute(
            "SELECT password_hash FROM users WHERE email = ?",
            (test_user_data["email"],),
        ).fetchone()

    assert row is not None
    stored_hash = row[0]
    assert stored_hash != test_user_data["password"]
    assert test_user_data["password"] not in stored_hash
    assert password_hash.verify(test_user_data["password"], stored_hash)
