"""Architecture tests for the Agents module dependency boundaries."""

import inspect

import pytest
from fastapi import Request
from fastapi.params import Depends as DependsParam
from fastapi.routing import APIRoute
from pydantic_core import PydanticUndefined

from api.core.database import get_db
from api.main import app
from api.modules.agents import router as agents_router_module
from api.modules.agents.router import (
    CreateAgentRequest,
    get_service,
    require_team_member,
)
from api.modules.agents.router import router as agents_router
from api.modules.teams.router import get_current_user_id

PRODUCTION_AUTH_REASON = (
    "get_current_user_id() is a development placeholder returning 1; "
    "replace it with an authentication dependency that validates the "
    "caller's identity before multi-tenant use"
)


def _dependency_calls(dependant):
    """Yield every callable in a FastAPI dependency graph."""
    for sub_dependant in dependant.dependencies:
        yield sub_dependant.call
        yield from _dependency_calls(sub_dependant)


def test_agent_router_is_registered_on_app():
    assert "/teams/{team_id}/agents/" in app.openapi()["paths"]


def test_every_agent_route_requires_team_membership():
    routes = [route for route in agents_router.routes if isinstance(route, APIRoute)]
    assert len(routes) == 2

    for route in routes:
        assert require_team_member in list(_dependency_calls(route.dependant)), (
            route.path
        )


def test_membership_dependency_uses_identity_and_db():
    """Team membership is checked against the injected identity and session."""
    params = inspect.signature(require_team_member).parameters

    assert isinstance(params["user_id"].default, DependsParam)
    assert params["user_id"].default.dependency is get_current_user_id
    assert isinstance(params["db"].default, DependsParam)
    assert params["db"].default.dependency is get_db


def test_agent_service_uses_only_injected_db_dependency():
    db_param = inspect.signature(get_service).parameters["db"]
    assert isinstance(db_param.default, DependsParam)
    assert db_param.default.dependency is get_db

    for route in agents_router.routes:
        if isinstance(route, APIRoute):
            assert get_db in list(_dependency_calls(route.dependant)), route.path


def test_allowed_tools_uses_factory_default():
    """Schema list fields must not use a shared mutable default."""
    field = CreateAgentRequest.model_fields["allowed_tools"]
    assert field.default is PydanticUndefined
    assert field.default_factory is list


def test_agent_router_does_not_open_its_own_db_connection():
    source = inspect.getsource(agents_router_module)
    assert "SessionLocal" not in source
    assert "create_async_engine" not in source
    assert "from api.core.database import engine" not in source


@pytest.mark.xfail(strict=True, reason=PRODUCTION_AUTH_REASON)
def test_current_user_dependency_requires_verified_credentials():
    """Production gate: identity must be derived from request credentials.

    Strict xfail: once real authentication replaces the placeholder and this
    test starts passing, the xfail marker must be removed.
    """
    params = inspect.signature(get_current_user_id).parameters
    assert params, PRODUCTION_AUTH_REASON
    assert any(
        isinstance(param.default, DependsParam) or param.annotation is Request
        for param in params.values()
    ), PRODUCTION_AUTH_REASON
