from typing import Annotated

from fastapi import BackgroundTasks, Depends, HTTPException, UploadFile

from database.minio import StorageDep
from models.models import User
from repositories.token import TokenRepoDep
from repositories.user import UserRepoDep
from schemas.user import (
    ChangePasswordScheme,
    ResendVerificationScheme,
    UpdateProfileScheme,
    UserAddScheme,
    UserLoginScheme,
    UserMeScheme,
)
from utils.email_verification import create_token, decode_token
from utils.image import MAX_AVATAR_SIZE, read_and_validate_image
from utils.jwt import (
    REFRESH_EXPIRE_SECONDS,
    create_access_token,
    create_refresh_token,
    decode_token as decode_jwt_token,
)
from utils.mail import send_verification_email
from utils.password_hash import hashing_password, verify_password


class AuthService:
    def __init__(self, repo: UserRepoDep, token_repo: TokenRepoDep, storage: StorageDep):
        self.repo = repo
        self.token_repo = token_repo
        self.storage = storage

    def _to_me_schema(self, user: User) -> UserMeScheme:
        avatar_url = self.storage.get_image_url(user.avatar_key) if user.avatar_key else None
        return UserMeScheme(
            id=user.id,
            username=user.username,
            name=user.name,
            surname=user.surname,
            email=user.email,
            role=user.role,
            avatar_url=avatar_url,
        )

    async def register(self, data: UserAddScheme, background: BackgroundTasks) -> dict:
        user = await self.repo.check_user_exists(data.email, data.username)
        if user:
            if user.username == data.username:
                raise HTTPException(status_code=409, detail="Username already exists")
            raise HTTPException(status_code=409, detail="Email already exists")

        await self.repo.add_user(data, hashing_password(data.password))
        await self.token_repo.acquire_resend_lock(data.email, ttl_seconds=60)
        token = create_token(data.email)
        background.add_task(send_verification_email, data.email, token)
        return {"message": "Check your email to verificate account"}

    async def resend_verification(
        self,
        data: ResendVerificationScheme,
        background: BackgroundTasks,
    ) -> dict:
        allowed = await self.token_repo.acquire_resend_lock(data.email, ttl_seconds=60)
        if not allowed:
            raise HTTPException(
                status_code=429,
                detail="Please wait 60 seconds before requesting another verification email",
            )

        user = await self.repo.get_user_by_email(data.email)
        if user and not user.is_verified:
            token = create_token(user.email)
            background.add_task(send_verification_email, user.email, token)

        return {
            "message": "If the account exists and is not verified, a verification email has been sent"
        }

    async def validate_verification_token(self, token: str) -> str:
        email = decode_token(token)
        user = await self.repo.get_user_by_email(email)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return email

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

    def get_me(self, current_user: User) -> UserMeScheme:
        return self._to_me_schema(current_user)

    async def update_profile(self, current_user: User, data: UpdateProfileScheme) -> UserMeScheme:
        updated_user = await self.repo.update_profile(
            current_user,
            name=data.name,
            surname=data.surname,
        )
        return self._to_me_schema(updated_user)

    async def update_avatar(self, current_user: User, avatar: UploadFile) -> UserMeScheme:
        content, ext = await read_and_validate_image(avatar, max_size=MAX_AVATAR_SIZE)
        new_key = await self.storage.upload_image(
            content,
            avatar.content_type,
            ext,
            folder="avatars",
        )
        old_key = current_user.avatar_key

        try:
            updated_user = await self.repo.update_avatar(current_user, new_key)
        except Exception:
            await self.repo.session.rollback()
            await self.storage.delete_image(new_key)
            raise

        if old_key:
            await self.storage.delete_image(old_key)

        return self._to_me_schema(updated_user)

    async def delete_avatar(self, current_user: User) -> UserMeScheme:
        old_key = current_user.avatar_key
        if not old_key:
            return self._to_me_schema(current_user)

        updated_user = await self.repo.update_avatar(current_user, None)
        await self.storage.delete_image(old_key)
        return self._to_me_schema(updated_user)

    async def delete_user_by_admin(self, user_id: int, admin_user: User) -> dict:
        if user_id == admin_user.id:
            raise HTTPException(status_code=400, detail="Cannot delete your own account")

        user = await self.repo.get_user_with_posts(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        if user.role == "admin":
            raise HTTPException(status_code=403, detail="Cannot delete another admin")

        keys_to_delete = [post.image_key for post in user.posts if post.image_key]
        if user.avatar_key:
            keys_to_delete.append(user.avatar_key)

        await self.repo.delete_user(user)
        for key in keys_to_delete:
            await self.storage.delete_image(key)

        return {"message": "User deleted"}


AuthServiceDep = Annotated[AuthService, Depends()]
