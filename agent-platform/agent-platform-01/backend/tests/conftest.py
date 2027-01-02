"""Shared fixtures for backend tests."""

import asyncio
import uuid
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from api.core.database import Base, get_db
from api.main import app
from api.modules.executions.queue import execution_queue
from api.modules.identity.models import User
from api.modules.integrations.connectors.github import GitHubConnector
from api.modules.integrations.router import get_github_service
from api.modules.integrations.service import GitHubService
from api.modules.teams.repo import TeamRepository
from api.modules.teams.router import get_current_user_id
from api.modules.teams.service import TeamService


@pytest.fixture(scope="function")
def db_file(tmp_path: Path) -> Path:
    """Path to a fresh SQLite database file for each test."""
    return tmp_path / "test.db"


@pytest.fixture(scope="function")
async def async_db_engine(db_file: Path):
    """Create a fresh async SQLAlchemy engine with tables for each test."""
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture(scope="function")
async def async_db_session(async_db_engine):
    """Create a fresh async database session for each test."""
    session_factory = async_sessionmaker(
        async_db_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with session_factory() as session:
        yield session


@pytest.fixture(scope="function")
def client(db_file: Path):
    """Create a FastAPI test client backed by a fresh database per test.

    Tables are created synchronously before the test so that the async engine
    used by the app can be used safely across TestClient's worker threads.
    """
    sync_engine = create_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=sync_engine)
    sync_engine.dispose()

    async_engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}", echo=False)
    session_factory = async_sessionmaker(
        async_engine, class_=AsyncSession, expire_on_commit=False
    )

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    yield TestClient(app)

    app.dependency_overrides.clear()
    asyncio.run(async_engine.dispose())


@pytest.fixture(scope="function")
def test_user_data():
    """Provide test user registration data."""
    return {
        "email": f"test{uuid.uuid4().hex[:6]}@example.com",
        "password": "password123",
    }


@pytest.fixture(scope="function")
def disabled_user_data():
    """Provide test disabled user data."""
    return {
        "email": f"disabled{uuid.uuid4().hex[:6]}@example.com",
        "password": "password123",
    }


@pytest.fixture(scope="function")
async def create_user(async_db_session):
    """Provide a factory that persists a user for team tests."""

    async def _create_user(email: str) -> User:
        user = User(email=email, password_hash="hashed_password")
        async_db_session.add(user)
        await async_db_session.commit()
        await async_db_session.refresh(user)
        return user

    return _create_user


@pytest.fixture(scope="function")
async def owner_user(create_user):
    """A persisted user acting as team creator/owner."""
    return await create_user("owner@example.com")


@pytest.fixture(scope="function")
async def other_user(create_user):
    """A second persisted user representing a different tenant."""
    return await create_user("other@example.com")


@pytest.fixture(scope="function")
def client_as(client):
    """Provide a helper that overrides the current-user identity dependency."""

    def _as(user_id: int):
        app.dependency_overrides[get_current_user_id] = lambda: user_id
        return client

    yield _as

    app.dependency_overrides.pop(get_current_user_id, None)


@pytest.fixture(scope="function")
async def owner_team(async_db_session, owner_user):
    """A team owned by owner_user."""
    return await TeamService(TeamRepository(async_db_session)).create_team(
        "Platform", owner_user.id
    )


@pytest.fixture(scope="function")
async def other_team(async_db_session, other_user):
    """A separate team owned by other_user."""
    return await TeamService(TeamRepository(async_db_session)).create_team(
        "External", other_user.id
    )


@pytest.fixture(scope="function")
async def github_connector():
    """Factory for a GitHubConnector backed by httpx.MockTransport (no network)."""

    created: list[GitHubConnector] = []

    async def _make(handler, token: str = "ghp_test_token") -> GitHubConnector:
        connector = GitHubConnector(token)
        headers = dict(connector.client.headers)
        base_url = connector.base_url
        await connector.client.aclose()
        connector.client = httpx.AsyncClient(
            transport=httpx.MockTransport(handler),
            base_url=base_url,
            headers=headers,
            timeout=15,
        )
        created.append(connector)
        return connector

    yield _make

    for connector in created:
        await connector.close()


@pytest.fixture(scope="function")
async def github_service(github_connector):
    """Factory for a GitHubService wired to a mocked connector."""

    async def _make(handler, token: str = "ghp_test_token") -> GitHubService:
        return GitHubService(await github_connector(handler, token))

    return _make


@pytest.fixture(scope="function")
async def github_api_client(client, github_service):
    """Override the GitHub service dependency with a MockTransport-backed service."""

    async def _configure(handler, token: str = "ghp_test_token"):
        service = await github_service(handler, token)
        app.dependency_overrides[get_github_service] = lambda: service
        return client

    yield _configure

    app.dependency_overrides.pop(get_github_service, None)


def _drain_execution_queue() -> None:
    # Do not call task_done(): tests may call complete_execution() without
    # dequeuing, so task_done() would be invoked twice for the same item.
    while not execution_queue.empty():
        execution_queue.get_nowait()


@pytest.fixture(scope="function")
def clean_execution_queue():
    """Isolate the module-level execution queue between tests."""
    _drain_execution_queue()
    yield execution_queue
    _drain_execution_queue()
