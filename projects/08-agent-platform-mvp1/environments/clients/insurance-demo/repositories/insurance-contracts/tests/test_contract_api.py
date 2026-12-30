from datetime import date
from uuid import UUID

CONTRACT_ID = "10000000-0000-4000-8000-000000000002"


def test_health_endpoint(client) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_list_contracts(client) -> None:
    response = client.get("/api/v1/contracts")

    assert response.status_code == 200
    assert len(response.json()) == 4


def test_get_contract(client) -> None:
    response = client.get(f"/api/v1/contracts/{CONTRACT_ID}")

    assert response.status_code == 200
    assert response.json()["contract_number"] == "POL-2026-0002"


def test_unknown_contract_returns_404(client) -> None:
    response = client.get(f"/api/v1/contracts/{UUID(int=999)}")

    assert response.status_code == 404


def test_renew_contract(client) -> None:
    response = client.post(
        f"/api/v1/contracts/{CONTRACT_ID}/renew",
        json={
            "reference_date": date(2026, 12, 1).isoformat(),
            "new_premium": "1100.00",
        },
    )

    assert response.status_code == 201
    assert response.json()["premium"] == "1100.00"
    assert response.json()["status"] == "active"


def test_invalid_renewal_returns_409(client) -> None:
    cancelled_id = "10000000-0000-4000-8000-000000000004"

    response = client.post(
        f"/api/v1/contracts/{cancelled_id}/renew",
        json={"reference_date": "2026-12-01"},
    )

    assert response.status_code == 409
