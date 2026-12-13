from typing import Annotated

from fastapi import BackgroundTasks, Depends, HTTPException

from models.models import User
from repositories.token import TokenRepoDep
from repositories.user import UserRepoDep
from schemas.user import ChangePasswordScheme, UserAddScheme, UserLoginScheme
from utils.email_verification import create_token, decode_token
from utils.jwt import (
    REFRESH_EXPIRE_SECONDS,
    create_access_token,
    create_refresh_token,
    decode_token as decode_jwt_token,
)
from utils.mail import send_verification_email
from utils.password_hash import hashing_password, verify_password


class AuthService:
    def __init__(self, repo: UserRepoDep, token_repo: TokenRepoDep):
        self.repo = repo
        self.token_repo = token_repo

    async def register(self, data: UserAddScheme, background: BackgroundTasks) -> dict:
        user = await self.repo.check_user_exists(data.email, data.username)
        if user:
            if user.username == data.username:
                raise HTTPException(status_code=409, detail="Username already exists")
            raise HTTPException(status_code=409, detail="Email already exists")

        await self.repo.add_user(data, hashing_password(data.password))
        token = create_token(data.email)
        background.add_task(send_verification_email, data.email, token)
        return {"message": "Check your email to verificate account"}

    async def verify_email(self, token: str) -> dict:
        email = decode_token(token)
        updated = await self.repo.change_verification_status(email)
        if not updated:
            raise HTTPException(status_code=404, detail="User not found")
        return {"message": "Email successfully verified"}

    async def login(self, data: UserLoginScheme) -> tuple[str, str]:
        user = await self.repo.get_user(data.username)
        if not user or not verify_password(data.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Wrong username or password")
        if not user.is_verified:
            raise HTTPException(status_code=403, detail="Email is not verified")

        access_token = create_access_token(user.id, user.role)
        refresh_token, jti = create_refresh_token(user.id, user.role)
        await self.token_repo.save_refresh_token(jti, user.id, REFRESH_EXPIRE_SECONDS)
        return access_token, refresh_token

    async def refresh(self, refresh_token: str | None) -> tuple[str, str]:
        if not refresh_token:
            raise HTTPException(status_code=401, detail="Refresh token missing")

        payload = decode_jwt_token(refresh_token, expected_type="refresh")
        jti = payload.get("jti")
        if not jti:
            raise HTTPException(status_code=401, detail="Invalid refresh token payload")

        user_id = int(payload["sub"])
        stored_user_id = await self.token_repo.get_user_id_by_jti(jti)
        if stored_user_id is None or stored_user_id != user_id:
            raise HTTPException(status_code=401, detail="Refresh token revoked or invalid")

        user = await self.repo.get_user_by_id(user_id)
        if not user or not user.is_verified:
            await self.token_repo.delete_refresh_token(jti)
            raise HTTPException(status_code=401, detail="User not found or not verified")

        await self.token_repo.delete_refresh_token(jti)
        new_access_token = create_access_token(user.id, user.role)
        new_refresh_token, new_jti = create_refresh_token(user.id, user.role)
        await self.token_repo.save_refresh_token(new_jti, user.id, REFRESH_EXPIRE_SECONDS)
        return new_access_token, new_refresh_token

    async def logout(self, refresh_token: str | None) -> None:
        if not refresh_token:
            return
        try:
            payload = decode_jwt_token(refresh_token, expected_type="refresh")
            jti = payload.get("jti")
            if jti:
                await self.token_repo.delete_refresh_token(jti)
        except HTTPException:
            pass

    async def change_password(self, current_user: User, data: ChangePasswordScheme) -> dict:
        if not verify_password(data.old_password, current_user.password_hash):
            raise HTTPException(status_code=400, detail="Wrong old password")
        if data.old_password == data.new_password:
            raise HTTPException(
                status_code=400,
                detail="New password must be different from the old password",
            )

        await self.repo.update_password(current_user, hashing_password(data.new_password))
        return {"message": "Password successfully changed"}


AuthServiceDep = Annotated[AuthService, Depends()]
