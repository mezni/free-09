from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from enum import StrEnum
from uuid import UUID, uuid4

from insurance_contracts.domain.exceptions import ContractNotRenewableError


class ContractStatus(StrEnum):
    ACTIVE = "active"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


@dataclass(frozen=True, slots=True)
class InsuranceContract:
    id: UUID
    contract_number: str
    customer_id: str
    product_code: str
    start_date: date
    end_date: date
    premium: Decimal
    currency: str
    status: ContractStatus

    def __post_init__(self) -> None:
        if not self.contract_number.strip():
            raise ValueError("Contract number is required.")

        if not self.customer_id.strip():
            raise ValueError("Customer ID is required.")

        if not self.product_code.strip():
            raise ValueError("Product code is required.")

        if self.end_date <= self.start_date:
            raise ValueError("Contract end date must be after start date.")

        if self.premium <= Decimal("0"):
            raise ValueError("Contract premium must be positive.")

        if len(self.currency) != 3 or not self.currency.isalpha():
            raise ValueError("Currency must be a three-letter code.")

    def can_be_renewed(
        self,
        *,
        reference_date: date,
        renewal_window_days: int = 60,
    ) -> bool:
        if self.status not in {
            ContractStatus.ACTIVE,
            ContractStatus.EXPIRED,
        }:
            return False

        renewal_start = self.end_date - timedelta(days=renewal_window_days)

        return renewal_start <= reference_date <= (self.end_date + timedelta(days=30))

    def renew(
        self,
        *,
        reference_date: date,
        new_premium: Decimal | None = None,
        renewal_window_days: int = 60,
    ) -> "InsuranceContract":
        if not self.can_be_renewed(
            reference_date=reference_date,
            renewal_window_days=renewal_window_days,
        ):
            raise ContractNotRenewableError(
                f"Contract {self.contract_number} cannot be renewed."
            )

        renewed_premium = new_premium if new_premium is not None else self.premium

        if renewed_premium <= Decimal("0"):
            raise ValueError("Renewed premium must be positive.")

        new_start_date = max(reference_date, self.end_date + timedelta(days=1))
        try:
            new_end_date = new_start_date.replace(year=new_start_date.year + 1)
        except ValueError:
            new_end_date = new_start_date.replace(
                year=new_start_date.year + 1,
                day=28,
            )

        return InsuranceContract(
            id=uuid4(),
            contract_number=f"{self.contract_number}-R",
            customer_id=self.customer_id,
            product_code=self.product_code,
            start_date=new_start_date,
            end_date=new_end_date,
            premium=renewed_premium,
            currency=self.currency,
            status=ContractStatus.ACTIVE,
        )
