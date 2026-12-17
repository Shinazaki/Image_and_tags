from typing import Annotated

from fastapi import Depends

from database.redis import RedisDep


class TokenRepository:
    def __init__(self, redis: RedisDep):
        self.redis = redis

    @staticmethod
    def _key(jti: str) -> str:
        return f"refresh:{jti}"

    async def save_refresh_token(self, jti: str, user_id: int, ttl_seconds: int) -> None:
        await self.redis.set(self._key(jti), str(user_id), ex=ttl_seconds)

    async def get_user_id_by_jti(self, jti: str) -> int | None:
        value = await self.redis.get(self._key(jti))
        return int(value) if value is not None else None

    async def delete_refresh_token(self, jti: str) -> None:
        await self.redis.delete(self._key(jti))

    @staticmethod
    def _resend_key(email: str) -> str:
        return f"resend_email:{email}"

    async def acquire_resend_lock(self, email: str, ttl_seconds: int = 60) -> bool:
        result = await self.redis.set(
            self._resend_key(email),
            "1",
            ex=ttl_seconds,
            nx=True,
        )
        return bool(result)


TokenRepoDep = Annotated[TokenRepository, Depends()]
