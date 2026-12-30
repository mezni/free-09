from dataclasses import replace
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from insurance_contracts.domain.contract import (
    ContractStatus,
    InsuranceContract,
)
from insurance_contracts.domain.exceptions import ContractNotRenewableError


@pytest.fixture
def renewable_contract() -> InsuranceContract:
    return InsuranceContract(
        id=uuid4(),
        contract_number="POL-TEST-0001",
        customer_id="CUS-TEST-0001",
        product_code="AUTO-PREMIUM",
        start_date=date(2026, 1, 1),
        end_date=date(2027, 1, 1),
        premium=Decimal("1200.00"),
        currency="CAD",
        status=ContractStatus.ACTIVE,
    )


def test_contract_rejects_non_positive_premium() -> None:
    with pytest.raises(ValueError, match="must be positive"):
        InsuranceContract(
            id=uuid4(),
            contract_number="POL-TEST-0001",
            customer_id="CUS-TEST-0001",
            product_code="AUTO-PREMIUM",
            start_date=date(2026, 1, 1),
            end_date=date(2027, 1, 1),
            premium=Decimal("0"),
            currency="CAD",
            status=ContractStatus.ACTIVE,
        )


def test_contract_is_renewable_within_renewal_window(
    renewable_contract: InsuranceContract,
) -> None:
    assert renewable_contract.can_be_renewed(reference_date=date(2026, 12, 1))


def test_contract_is_not_renewable_outside_renewal_window(
    renewable_contract: InsuranceContract,
) -> None:
    assert not renewable_contract.can_be_renewed(reference_date=date(2026, 9, 1))


def test_cancelled_contract_cannot_be_renewed(
    renewable_contract: InsuranceContract,
) -> None:
    cancelled = replace(
        renewable_contract,
        status=ContractStatus.CANCELLED,
    )

    with pytest.raises(ContractNotRenewableError):
        cancelled.renew(reference_date=date(2026, 12, 1))


def test_renewal_creates_a_new_contract(
    renewable_contract: InsuranceContract,
) -> None:
    renewed = renewable_contract.renew(
        reference_date=date(2026, 12, 1),
        new_premium=Decimal("1350.00"),
    )

    assert renewed.id != renewable_contract.id
    assert renewed.contract_number == "POL-TEST-0001-R"
    assert renewed.start_date == date(2027, 1, 2)
    assert renewed.end_date == date(2028, 1, 2)
    assert renewed.premium == Decimal("1350.00")
    assert renewed.status == ContractStatus.ACTIVE
