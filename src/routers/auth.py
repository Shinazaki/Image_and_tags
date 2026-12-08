from fastapi import APIRouter, BackgroundTasks

from schemas.user import UserAddScheme, UserLoginScheme
from services.auth import AuthServiceDep

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


@router.post("/register", summary="Registration")
async def registration(data: UserAddScheme, service: AuthServiceDep, background: BackgroundTasks):
    return await service.register(data, background)


@router.get("/register/verify", summary="Email verification")
async def verify_email(token: str, service: AuthServiceDep):
    return await service.verify_email(token)


@router.post("/login", summary="Login")
async def login(data: UserLoginScheme, service: AuthServiceDep):
    return await service.login(data)
