"""Integration tests for the Executions API endpoints."""

import pytest

from api.modules.executions.queue import complete_execution, dequeue_execution
from api.modules.executions.repo import ExecutionRepository


@pytest.mark.asyncio
async def test_create_execution(client, clean_execution_queue, async_db_session):
    """POST /executions creates a pending execution and enqueues its id."""
    response = client.post(
        "/executions/",
        json={"agent_id": 1, "team_id": 2, "prompt": "Summarize"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "pending"
    assert isinstance(body["id"], int)
    assert await dequeue_execution() == body["id"]
    complete_execution()

    execution = await ExecutionRepository(async_db_session).get_by_id(body["id"])
    assert execution.agent_id == 1
    assert execution.team_id == 2
    assert execution.prompt == "Summarize"
    assert execution.status == "pending"
    assert execution.config_snapshot == {}


def test_create_execution_requires_prompt(client):
    """A blank prompt is rejected by the request schema."""
    response = client.post(
        "/executions/", json={"agent_id": 1, "team_id": 2, "prompt": ""}
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_status_transition_visible_via_api(
    client, clean_execution_queue, async_db_session
):
    """The API reflects pending -> running -> completed status updates."""
    created = client.post(
        "/executions/",
        json={"agent_id": 1, "team_id": 2, "prompt": "Summarize"},
    ).json()
    complete_execution()
    execution_id = created["id"]
    repo = ExecutionRepository(async_db_session)

    pending = client.get(f"/executions/{execution_id}")
    assert pending.status_code == 200
    assert pending.json() == {
        "id": execution_id,
        "status": "pending",
        "result": None,
    }

    await repo.update_status(execution_id, "running")
    running = client.get(f"/executions/{execution_id}")
    assert running.json()["status"] == "running"
    assert running.json()["result"] is None

    await repo.update_status(execution_id, "completed", "Summary ready")
    completed = client.get(f"/executions/{execution_id}")
    assert completed.json() == {
        "id": execution_id,
        "status": "completed",
        "result": "Summary ready",
    }


@pytest.mark.asyncio
async def test_error_status_visible_via_api(
    client, clean_execution_queue, async_db_session
):
    """A failed execution exposes its status and error message."""
    created = client.post(
        "/executions/",
        json={"agent_id": 1, "team_id": 2, "prompt": "Summarize"},
    ).json()
    complete_execution()

    await ExecutionRepository(async_db_session).update_status(
        created["id"], "failed", "Executor crashed"
    )

    response = client.get(f"/executions/{created['id']}")
    assert response.status_code == 200
    assert response.json() == {
        "id": created["id"],
        "status": "failed",
        "result": "Executor crashed",
    }


def test_get_execution_not_found(client):
    """Fetching an unknown execution returns 404."""
    response = client.get("/executions/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Execution not found"
