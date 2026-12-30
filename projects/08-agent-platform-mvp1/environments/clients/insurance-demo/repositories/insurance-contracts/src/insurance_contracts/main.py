from fastapi import FastAPI

from insurance_contracts.api.routes import contracts, health
from insurance_contracts.application.contract_service import ContractService
from insurance_contracts.infrastructure.memory_contract_repository import (
    InMemoryContractRepository,
)


def create_app() -> FastAPI:
    app = FastAPI(
        title="Insurance Contracts API",
        description=(
            "Simulated insurance contract management API "
            "for the insurance-demo environment."
        ),
        version="0.1.0",
    )

    repository = InMemoryContractRepository()
    app.state.contract_service = ContractService(repository)

    app.include_router(health.router)
    app.include_router(contracts.router)

    return app


app = create_app()
