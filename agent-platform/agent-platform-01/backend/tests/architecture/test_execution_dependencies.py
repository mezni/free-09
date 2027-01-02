"""Architecture tests for the Executions module dependency boundaries."""

import inspect

from fastapi.params import Depends as DependsParam
from fastapi.routing import APIRoute

from api.core.database import get_db
from api.main import app
from api.modules.executions import queue as execution_queue_module
from api.modules.executions import router as executions_router_module
from api.modules.executions import service as executions_service_module
from api.modules.executions.models import Execution
from api.modules.executions.router import get_service
from api.modules.executions.router import router as executions_router


def _dependency_calls(dependant):
    """Yield every callable in a FastAPI dependency graph."""
    for sub_dependant in dependant.dependencies:
        yield sub_dependant.call
        yield from _dependency_calls(sub_dependant)


def test_execution_router_is_registered_on_app():
    paths = app.openapi()["paths"]
    assert "/executions/" in paths
    assert "/executions/{execution_id}" in paths


def test_every_execution_route_uses_injected_service():
    routes = [r for r in executions_router.routes if isinstance(r, APIRoute)]
    assert len(routes) == 2

    for route in routes:
        assert get_service in list(_dependency_calls(route.dependant)), route.path


def test_execution_service_uses_only_injected_db_dependency():
    db_param = inspect.signature(get_service).parameters["db"]
    assert isinstance(db_param.default, DependsParam)
    assert db_param.default.dependency is get_db

    for route in executions_router.routes:
        if isinstance(route, APIRoute):
            assert get_db in list(_dependency_calls(route.dependant)), route.path


def test_execution_service_enqueues_on_shared_local_queue():
    """Enqueue calls go through the shared local queue module."""
    assert (
        executions_service_module.enqueue_execution
        is execution_queue_module.enqueue_execution
    )


def test_execution_model_defaults_to_pending():
    """The database model itself defaults new executions to pending."""
    assert Execution.status.default.arg == "pending"


def test_execution_router_does_not_open_its_own_db_connection():
    source = inspect.getsource(executions_router_module)
    assert "SessionLocal" not in source
    assert "create_async_engine" not in source
    assert "from api.core.database import engine" not in source
