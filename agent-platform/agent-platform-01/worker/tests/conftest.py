"""Shared fixtures for worker tests using the local DB/queue adapter and fake SDK."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from api.core import database
from api.core.database import Base
from api.modules.executions import queue as execution_queue_module
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from worker import adapter


@pytest.fixture(autouse=True)
def fresh_execution_queue(monkeypatch):
    """Give every test a fresh queue so asyncio.Queue never spans event loops."""
    queue = asyncio.Queue()
    monkeypatch.setattr(execution_queue_module, "execution_queue", queue)
    return queue


def _drain_queue() -> None:
    while not execution_queue_module.execution_queue.empty():
        execution_queue_module.execution_queue.get_nowait()


@pytest.fixture
async def worker_db(tmp_path, monkeypatch):
    """Point the shared adapter's DB session factory at a fresh SQLite file."""
    db_file = tmp_path / "worker.db"
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}", echo=False)
    session_factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    monkeypatch.setattr(database, "SessionLocal", session_factory)
    monkeypatch.setattr(adapter, "SessionLocal", session_factory)

    _drain_queue()
    yield session_factory
    _drain_queue()

    await engine.dispose()


class FakeCopilotSession:
    """In-memory stand-in for copilot.CopilotSession."""

    def __init__(self, content: str = "Mocked Copilot response"):
        self.content = content
        self.disconnect = AsyncMock()
        self.send_and_wait = AsyncMock(
            return_value=SimpleNamespace(data=SimpleNamespace(content=content))
        )


class FakeCopilotClient:
    """In-memory stand-in for copilot.CopilotClient; never spawns the CLI."""

    def __init__(self, content: str = "Mocked Copilot response", *, error=None):
        self.start = AsyncMock()
        self.stop = AsyncMock()
        self.session = FakeCopilotSession(content)
        self.create_session = AsyncMock(
            side_effect=error if error else None, return_value=self.session
        )


class FakeExecutor:
    """In-memory stand-in for ExecutionExecutor."""

    def __init__(self, result: str = "Execution completed"):
        self.result = result
        self.payloads: list[dict] = []
        self.start = AsyncMock()
        self.stop = AsyncMock()

    async def execute(self, execution: dict) -> str:
        self.payloads.append(execution)
        return self.result


@pytest.fixture
def fake_copilot_client(monkeypatch):
    """Factory that patches CopilotAgent's client with a FakeCopilotClient."""
    from worker.agents import copilot_agent

    created: list[FakeCopilotClient] = []

    def _make(content: str = "Mocked Copilot response", *, error=None):
        client = FakeCopilotClient(content, error=error)
        monkeypatch.setattr(
            copilot_agent.CopilotAgent,
            "__init__",
            lambda self, *a, **kw: setattr(self, "client", client),
        )
        created.append(client)
        return client

    return _make


@pytest.fixture
def fake_executor():
    return FakeExecutor()
