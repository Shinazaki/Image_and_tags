from typing import Annotated

from fastapi import BackgroundTasks, Depends, HTTPException

from repositories.user import UserRepoDep
from schemas.user import UserAddScheme, UserLoginScheme
from utils.email_verification import create_token, decode_token
from utils.mail import send_verification_email
from utils.password_hash import hashing_password, verify_password


class AuthService:
    def __init__(self, repo: UserRepoDep):
        self.repo = repo

    async def register(self, data: UserAddScheme, background: BackgroundTasks):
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

    async def login(self, data: UserLoginScheme) :
        user = await self.repo.get_user(data.username)
        if not user:
            raise HTTPException(status_code=401, detail="Wrong username or password")
        if verify_password(data.password, user.password_hash):
            if not user.is_verified:
                raise HTTPException(status_code=403, detail="Email is not verified")
            return {"JWT": "exists"}
        raise HTTPException(status_code=401, detail="Wrong username or password")


AuthServiceDep = Annotated[AuthService, Depends()]
