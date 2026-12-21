from typing import Annotated

from fastapi import Cookie, Depends, HTTPException

from models.models import User
from repositories.user import UserRepoDep
from utils.jwt import decode_token


async def get_access_payload(
    access_token: Annotated[str | None, Cookie()] = None,
) -> dict:
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return decode_token(access_token, expected_type="access")


AccessPayloadDep = Annotated[dict, Depends(get_access_payload)]


async def get_current_user(
    payload: AccessPayloadDep,
    repo: UserRepoDep,
) -> User:
    user_id = int(payload["sub"])
    user = await repo.get_user_by_id(user_id)
    if not user or not user.is_verified:
        raise HTTPException(status_code=401, detail="User not found or not verified")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def get_optional_current_user(
    repo: UserRepoDep,
    access_token: Annotated[str | None, Cookie()] = None,
) -> User | None:
    if not access_token:
        return None
    try:
        payload = decode_token(access_token, expected_type="access")
    except HTTPException:
        return None
    user_id = int(payload["sub"])
    user = await repo.get_user_by_id(user_id)
    if not user or not user.is_verified:
        return None
    return user


OptionalCurrentUserDep = Annotated[User | None, Depends(get_optional_current_user)]


async def require_admin(
    payload: AccessPayloadDep,
    repo: UserRepoDep,
) -> User:
    if payload.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    user_id = int(payload["sub"])
    user = await repo.get_user_by_id(user_id)
    if not user or not user.is_verified:
        raise HTTPException(status_code=401, detail="User not found or not verified")
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


AdminUserDep = Annotated[User, Depends(require_admin)]
