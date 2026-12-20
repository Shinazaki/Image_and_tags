from typing import Annotated

from fastapi import Depends
from sqlalchemy import or_, select

from models.models import User
from repositories.base import BaseRepository
from schemas.user import UserAddScheme


class UserRepository(BaseRepository):

    async def add_user(self, data: UserAddScheme, hashed_password: str) -> None:
        user = User(
            username=data.username,
            name=data.name,
            surname=data.surname,
            email=data.email,
            password_hash=hashed_password,
        )
        self.session.add(user)
        await self.session.commit()

    async def check_user_exists(self, email: str, username: str) -> User | None:
        query = select(User).where(or_(User.email == email, User.username == username))
        return (await self.session.scalars(query)).first()

    async def get_user(self, username: str) -> User | None:
        query = select(User).where(User.username == username)
        return await self.session.scalar(query)

    async def get_user_by_id(self, user_id: int) -> User | None:
        query = select(User).where(User.id == user_id)
        return await self.session.scalar(query)

    async def get_user_by_email(self, email: str) -> User | None:
        query = select(User).where(User.email == email)
        return await self.session.scalar(query)

    async def change_verification_status(self, email: str) -> bool:
        user = await self.session.scalar(select(User).where(User.email == email))
        if not user:
            return False
        user.is_verified = True
        await self.session.commit()
        return True

    async def update_password(self, user: User, hashed_password: str) -> None:
        user.password_hash = hashed_password
        await self.session.commit()

    async def update_avatar(self, user: User, avatar_key: str | None) -> User:
        user.avatar_key = avatar_key
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update_name(self, user: User, name: str) -> User:
        user.name = name
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def update_surname(self, user: User, surname: str) -> User:
        user.surname = surname
        await self.session.commit()
        await self.session.refresh(user)
        return user


UserRepoDep = Annotated[UserRepository, Depends()]
