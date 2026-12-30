from datetime import date
from decimal import Decimal
from typing import Protocol
from uuid import UUID

from insurance_contracts.domain.contract import InsuranceContract
from insurance_contracts.domain.exceptions import ContractNotFoundError


class ContractRepository(Protocol):
    def get_by_id(self, contract_id: UUID) -> InsuranceContract | None: ...

    def list_all(self) -> list[InsuranceContract]: ...

    def save(self, contract: InsuranceContract) -> None: ...


class ContractService:
    def __init__(self, repository: ContractRepository) -> None:
        self._repository = repository

    def list_contracts(self) -> list[InsuranceContract]:
        return self._repository.list_all()

    def get_contract(self, contract_id: UUID) -> InsuranceContract:
        contract = self._repository.get_by_id(contract_id)

        if contract is None:
            raise ContractNotFoundError(f"Contract {contract_id} was not found.")

        return contract

    def renew_contract(
        self,
        contract_id: UUID,
        *,
        reference_date: date,
        new_premium: Decimal | None = None,
    ) -> InsuranceContract:
        original = self.get_contract(contract_id)

        renewed = original.renew(
            reference_date=reference_date,
            new_premium=new_premium,
        )

        self._repository.save(renewed)

        return renewed
