"""Architecture tests for the Teams module dependency boundaries."""

import inspect

import pytest
from fastapi import Request
from fastapi.params import Depends as DependsParam
from fastapi.routing import APIRoute

from api.core.database import get_db
from api.main import app
from api.modules.teams import router as teams_router_module
from api.modules.teams.router import (
    get_current_user_id,
    get_service,
)
from api.modules.teams.router import router as teams_router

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


def test_team_router_is_registered_on_app():
    assert app.openapi()["paths"].keys() >= {"/teams/", "/teams/{team_id}"}


def test_every_team_route_depends_on_identity_dependency():
    routes = [route for route in teams_router.routes if isinstance(route, APIRoute)]
    assert len(routes) == 3

    for route in routes:
        assert get_current_user_id in list(_dependency_calls(route.dependant)), (
            route.path
        )


def test_no_route_hardcodes_a_user_id():
    """User identity must only enter endpoints through FastAPI dependencies."""
    for route in teams_router.routes:
        if not isinstance(route, APIRoute):
            continue
        for param in inspect.signature(route.endpoint).parameters.values():
            if param.name == "user_id":
                assert isinstance(param.default, DependsParam), route.path


def test_team_service_uses_only_injected_db_dependency():
    """The service gets its session through the shared get_db dependency."""
    db_param = inspect.signature(get_service).parameters["db"]
    assert isinstance(db_param.default, DependsParam)
    assert db_param.default.dependency is get_db

    for route in teams_router.routes:
        if isinstance(route, APIRoute):
            assert get_db in list(_dependency_calls(route.dependant)), route.path


def test_team_router_does_not_open_its_own_db_connection():
    source = inspect.getsource(teams_router_module)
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
