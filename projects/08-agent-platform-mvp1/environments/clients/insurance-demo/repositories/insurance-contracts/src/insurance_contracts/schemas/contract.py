from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from insurance_contracts.domain.contract import ContractStatus


class ContractResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    contract_number: str
    customer_id: str
    product_code: str
    start_date: date
    end_date: date
    premium: Decimal
    currency: str
    status: ContractStatus


class RenewalRequest(BaseModel):
    reference_date: date
    new_premium: Decimal | None = Field(default=None, gt=0)
