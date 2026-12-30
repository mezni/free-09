from datetime import date
from decimal import Decimal
from uuid import UUID

from insurance_contracts.domain.contract import (
    ContractStatus,
    InsuranceContract,
)


class InMemoryContractRepository:
    def __init__(self) -> None:
        self._contracts: dict[UUID, InsuranceContract] = {}
        self._load_seed_data()

    def get_by_id(self, contract_id: UUID) -> InsuranceContract | None:
        return self._contracts.get(contract_id)

    def list_all(self) -> list[InsuranceContract]:
        return sorted(
            self._contracts.values(),
            key=lambda contract: contract.contract_number,
        )

    def save(self, contract: InsuranceContract) -> None:
        self._contracts[contract.id] = contract

    def _load_seed_data(self) -> None:
        contracts = [
            InsuranceContract(
                id=UUID("10000000-0000-4000-8000-000000000001"),
                contract_number="POL-2026-0001",
                customer_id="CUS-0001",
                product_code="AUTO-PREMIUM",
                start_date=date(2025, 1, 1),
                end_date=date(2027, 1, 1),
                premium=Decimal("1250.00"),
                currency="CAD",
                status=ContractStatus.ACTIVE,
            ),
            InsuranceContract(
                id=UUID("10000000-0000-4000-8000-000000000002"),
                contract_number="POL-2026-0002",
                customer_id="CUS-0002",
                product_code="HOME-STANDARD",
                start_date=date(2025, 3, 1),
                end_date=date(2026, 12, 31),
                premium=Decimal("980.00"),
                currency="CAD",
                status=ContractStatus.ACTIVE,
            ),
            InsuranceContract(
                id=UUID("10000000-0000-4000-8000-000000000003"),
                contract_number="POL-2026-0003",
                customer_id="CUS-0003",
                product_code="LIFE-TERM",
                start_date=date(2024, 6, 1),
                end_date=date(2025, 6, 1),
                premium=Decimal("720.00"),
                currency="CAD",
                status=ContractStatus.EXPIRED,
            ),
            InsuranceContract(
                id=UUID("10000000-0000-4000-8000-000000000004"),
                contract_number="POL-2026-0004",
                customer_id="CUS-0004",
                product_code="AUTO-STANDARD",
                start_date=date(2025, 9, 1),
                end_date=date(2027, 9, 1),
                premium=Decimal("890.00"),
                currency="CAD",
                status=ContractStatus.CANCELLED,
            ),
        ]

        for contract in contracts:
            self.save(contract)
