"""Unit tests for the Identity Service."""

from unittest.mock import AsyncMock, patch

import pwdlib
import pytest

from api.modules.identity.models import User
from api.modules.identity.repo import UserRepository
from api.modules.identity.service import IdentityService


@pytest.fixture(scope="function")
def valid_hash():
    """Generate a valid pwdlib hash for testing."""
    return pwdlib.PasswordHash.recommended().hash("password123")


@pytest.fixture
def mock_db():
    """Create a mock async database session."""
    return AsyncMock()


@pytest.fixture
def user_repo(mock_db):
    """Create a UserRepository instance."""
    return UserRepository(mock_db)


@pytest.fixture
def identity_service(user_repo):
    """Create an IdentityService instance."""
    return IdentityService(user_repo)


@pytest.mark.asyncio
async def test_register_successful(identity_service, mock_db):
    """Test successful user registration."""
    # Mock repo.get_by_email to return None (no existing user)
    identity_service.repo.get_by_email = AsyncMock(return_value=None)

    # Mock repo.create to return a user object
    mock_user = User(id=1, email="test@example.com", password_hash="hashed_password")
    with patch.object(identity_service.repo, "create") as mock_create:
        mock_create.return_value = mock_user

        result = await identity_service.register("test@example.com", "password123")

        assert result is mock_user
        assert result.email == "test@example.com"
        mock_create.assert_awaited_once()


@pytest.mark.asyncio
async def test_register_email_already_registered(identity_service, mock_db):
    """Test registration with an email already in the database."""
    # Mock repo.get_by_email to return existing user
    existing_user = User(id=1, email="test@example.com", password_hash="hash")
    identity_service.repo.get_by_email = AsyncMock(return_value=existing_user)

    with pytest.raises(ValueError, match="Email already registered"):
        await identity_service.register("test@example.com", "password123")


@pytest.mark.asyncio
async def test_authenticate_valid_credentials(identity_service, mock_db, valid_hash):
    """Test login with correct password."""
    # Mock repo.get_by_email to return existing user with valid hash
    # Must explicitly set is_active=True since SQLAlchemy defaults aren't auto-applied
    user = User(
        id=1, email="test@example.com", password_hash=valid_hash, is_active=True
    )
    identity_service.repo.get_by_email = AsyncMock(return_value=user)

    # With a valid pwdlib hash, verify should work natively
    result = await identity_service.authenticate("test@example.com", "password123")

    assert result is not None
    assert result.email == "test@example.com"


@pytest.mark.asyncio
async def test_authenticate_invalid_password(identity_service, mock_db, valid_hash):
    """Test login with wrong password."""
    # Mock repo.get_by_email to return existing user with valid hash
    user = User(
        id=1, email="test@example.com", password_hash=valid_hash, is_active=True
    )
    identity_service.repo.get_by_email = AsyncMock(return_value=user)

    # Wrong password should fail verification
    result = await identity_service.authenticate("test@example.com", "wrong_password")

    assert result is None


@pytest.mark.asyncio
async def test_authenticate_disabled_user(identity_service, mock_db, valid_hash):
    """Test login with a disabled user."""
    # Mock repo.get_by_email to return existing user (disabled)
    user = User(
        id=1, email="test@example.com", password_hash=valid_hash, is_active=False
    )
    identity_service.repo.get_by_email = AsyncMock(return_value=user)

    # Even with correct password, disabled user should not login
    result = await identity_service.authenticate("test@example.com", "password123")

    assert result is None  # Should return None because user is not active


@pytest.mark.asyncio
async def test_password_not_stored_in_clear(identity_service, mock_db):
    """Test that password is hashed before storage."""
    # Mock repo.get_by_email to return None (no existing user)
    identity_service.repo.get_by_email = AsyncMock(return_value=None)

    # Mock the password hashing
    with patch(
        "api.modules.identity.service.password_hash.hash",
        return_value="hashed_password_value",
    ) as mock_hash:
        # Mock repo.create
        mock_user = User(
            id=1,
            email="test@example.com",
            password_hash="hashed_password_value",
            is_active=True,
        )
        with patch.object(identity_service.repo, "create") as mock_create:
            mock_create.return_value = mock_user

            result = await identity_service.register("test@example.com", "password123")

            # Verify the hash method was called with the plain password
            mock_hash.assert_called_once_with("password123")

            # Verify the stored hash is not the plain password
            assert result.password_hash != "password123"
            assert len(result.password_hash) > 20
