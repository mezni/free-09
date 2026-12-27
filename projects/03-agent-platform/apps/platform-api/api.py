from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from service import agents, execution, invoke


app = FastAPI(
    title="Enterprise Agent Platform",
    description="Central API for enterprise agent discovery and execution.",
    version="0.2.0",
)


class InvocationRequest(BaseModel):
    """Request to execute a registered agent."""

    model_config = ConfigDict(extra="forbid")

    agent: str = Field(
        default="code-review-agent",
        min_length=1,
        max_length=128,
    )
    code: str = Field(
        min_length=1,
        max_length=100_000,
    )
    user: str = Field(
        default="demo-developer",
        min_length=1,
        max_length=128,
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Return the API health status."""
    return {"status": "ok"}


@app.get("/agents")
def list_agents():
    """Return enabled agents from the registry."""
    try:
        return agents()
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@app.post("/executions")
def create_execution(request: InvocationRequest):
    """Invoke an agent through the platform service."""
    try:
        return invoke(
            request.agent,
            request.code,
            request.user,
        )
    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@app.get("/executions/{execution_id}")
def get_execution(execution_id: str):
    """Retrieve a previously persisted execution."""
    try:
        result = execution(execution_id)
        if result is None:
            raise HTTPException(
                status_code=404,
                detail="Execution not found",
            )
        return result
    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc
