import pytest
from fastapi.testclient import TestClient

from insurance_contracts.main import create_app


@pytest.fixture
def client() -> TestClient:
    app = create_app()
    return TestClient(app)
