import os
from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, Response

from dependencies.auth import CurrentUserDep
from schemas.user import (
    ChangePasswordScheme,
    ResendVerificationScheme,
    UserAddScheme,
    UserLoginScheme,
)
from services.auth import AuthServiceDep
from utils.jwt import ACCESS_EXPIRE_SECONDS, REFRESH_EXPIRE_SECONDS

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)


def _set_auth_cookies(response: Response, access_token: str, refresh_token: str) -> None:
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=ACCESS_EXPIRE_SECONDS,
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="lax",
        max_age=REFRESH_EXPIRE_SECONDS,
        path="/auth",
    )


def _clear_auth_cookies(response: Response) -> None:
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/auth")


@router.post("/register", summary="Registration")
async def registration(data: UserAddScheme, service: AuthServiceDep, background: BackgroundTasks):
    return await service.register(data, background)


@router.get("/register/verify", summary="Email verification")
async def verify_email(token: str, service: AuthServiceDep):
    return await service.verify_email(token)


@router.post("/resend-verification", summary="Resend verification email")
async def resend_verification(
    data: ResendVerificationScheme,
    service: AuthServiceDep,
    background: BackgroundTasks,
):
    return await service.resend_verification(data, background)


@router.post("/login", summary="Login")
async def login(data: UserLoginScheme, response: Response, service: AuthServiceDep):
    access_token, refresh_token = await service.login(data)
    _set_auth_cookies(response, access_token, refresh_token)
    return {"message": "Successfully logged in"}


@router.post("/refresh", summary="Refresh access token")
async def refresh(response: Response,service: AuthServiceDep,refresh_token: Annotated[str | None, Cookie()] = None,):
    new_access_token, new_refresh_token = await service.refresh(refresh_token)
    _set_auth_cookies(response, new_access_token, new_refresh_token)
    return {"message": "Tokens refreshed"}


@router.post("/logout", summary="Logout")
async def logout(response: Response,service: AuthServiceDep,refresh_token: Annotated[str | None, Cookie()] = None,):
    await service.logout(refresh_token)
    _clear_auth_cookies(response)
    return {"message": "Successfully logged out"}


@router.patch("/change-password", summary="Change password")
async def change_password(
    data: ChangePasswordScheme,
    current_user: CurrentUserDep,
    service: AuthServiceDep,
):
    return await service.change_password(current_user, data)
