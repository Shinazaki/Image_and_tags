from datetime import datetime
from typing import Annotated

from fastapi import Depends
from sqlalchemy import delete, or_, select
from sqlalchemy.orm import selectinload

from models.models import Post, User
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

    async def update_profile(
        self,
        user: User,
        name: str | None = None,
        surname: str | None = None,
    ) -> User:
        if name is not None:
            user.name = name
        if surname is not None:
            user.surname = surname
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def get_user_with_posts(self, user_id: int) -> User | None:
        query = (
            select(User)
            .options(selectinload(User.posts).selectinload(Post.tags))
            .where(User.id == user_id)
        )
        return await self.session.scalar(query)

    async def delete_user(self, user: User) -> None:
        for post in user.posts:
            for tag in post.tags:
                tag.usage_count = max(0, (tag.usage_count or 0) - 1)
        await self.session.delete(user)
        await self.session.commit()

    async def delete_expired_unverified_users(self, older_than: datetime) -> int:
        query = delete(User).where(
            User.is_verified.is_(False),
            User.created_at < older_than,
        )
        result = await self.session.execute(query)
        await self.session.commit()
        return result.rowcount or 0


UserRepoDep = Annotated[UserRepository, Depends()]
