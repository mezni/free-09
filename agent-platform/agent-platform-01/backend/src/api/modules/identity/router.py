from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.ext.asyncio import AsyncSession

from api.core.database import get_db
from api.modules.identity.repo import UserRepository
from api.modules.identity.service import IdentityService

router = APIRouter(prefix="/identity", tags=["Identity"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def get_service(db: AsyncSession = Depends(get_db)):
    return IdentityService(UserRepository(db))


@router.post("/register")
async def register(
    data: RegisterRequest,
    service: IdentityService = Depends(get_service),
):
    try:
        user = await service.register(data.email, data.password)
        return {"id": user.id, "email": user.email}
    except ValueError:
        raise HTTPException(409, "Email already registered")


@router.post("/login")
async def login(
    data: LoginRequest,
    service: IdentityService = Depends(get_service),
):
    user = await service.authenticate(data.email, data.password)

    if not user:
        raise HTTPException(401, "Invalid credentials")

    return {"id": user.id, "email": user.email}
