from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from insurance_contracts.application.contract_service import ContractService
from insurance_contracts.domain.contract import (
    ContractStatus,
)
from insurance_contracts.domain.exceptions import ContractNotFoundError
from insurance_contracts.infrastructure.memory_contract_repository import (
    InMemoryContractRepository,
)


def test_service_lists_seeded_contracts() -> None:
    service = ContractService(InMemoryContractRepository())

    contracts = service.list_contracts()

    assert len(contracts) == 4


def test_service_rejects_unknown_contract() -> None:
    service = ContractService(InMemoryContractRepository())

    with pytest.raises(ContractNotFoundError):
        service.get_contract(uuid4())


def test_service_renews_contract_and_persists_new_contract() -> None:
    repository = InMemoryContractRepository()
    service = ContractService(repository)

    original = repository.list_all()[1]

    renewed = service.renew_contract(
        original.id,
        reference_date=date(2026, 12, 1),
        new_premium=Decimal("1100.00"),
    )

    assert renewed.status == ContractStatus.ACTIVE
    assert renewed.premium == Decimal("1100.00")
    assert repository.get_by_id(renewed.id) == renewed
