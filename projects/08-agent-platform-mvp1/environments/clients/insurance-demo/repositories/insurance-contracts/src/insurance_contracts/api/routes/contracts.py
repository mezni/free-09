from uuid import UUID

from fastapi import APIRouter, HTTPException, Request, status

from insurance_contracts.application.contract_service import ContractService
from insurance_contracts.domain.exceptions import (
    ContractDomainError,
    ContractNotFoundError,
)
from insurance_contracts.schemas.contract import (
    ContractResponse,
    RenewalRequest,
)

router = APIRouter(prefix="/api/v1/contracts", tags=["contracts"])


def get_service(request: Request) -> ContractService:
    return request.app.state.contract_service


@router.get(
    "",
    response_model=list[ContractResponse],
)
def list_contracts(request: Request) -> list[ContractResponse]:
    contracts = get_service(request).list_contracts()
    return [ContractResponse.model_validate(item) for item in contracts]


@router.get(
    "/{contract_id}",
    response_model=ContractResponse,
)
def get_contract(
    contract_id: UUID,
    request: Request,
) -> ContractResponse:
    try:
        contract = get_service(request).get_contract(contract_id)
    except ContractNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return ContractResponse.model_validate(contract)


@router.post(
    "/{contract_id}/renew",
    response_model=ContractResponse,
    status_code=status.HTTP_201_CREATED,
)
def renew_contract(
    contract_id: UUID,
    payload: RenewalRequest,
    request: Request,
) -> ContractResponse:
    try:
        contract = get_service(request).renew_contract(
            contract_id,
            reference_date=payload.reference_date,
            new_premium=payload.new_premium,
        )
    except ContractNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except ContractDomainError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return ContractResponse.model_validate(contract)
