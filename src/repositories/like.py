from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select, text, update

from models.models import Post, PostLike
from repositories.base import BaseRepository


class LikeRepository(BaseRepository):

    async def get_like(self, user_id: int, post_id: int) -> PostLike | None:
        query = select(PostLike).where(
            PostLike.user_id == user_id,
            PostLike.post_id == post_id,
        )
        return await self.session.scalar(query)

    async def toggle_like(self, user_id: int, post_id: int) -> bool:
        try:
            await self.session.execute(
                text("SELECT pg_advisory_xact_lock(hashtextextended(:lock_key, 0))"),
                {"lock_key": f"post_like:{user_id}:{post_id}"},
            )

            existing_like = await self.get_like(user_id, post_id)
            if existing_like is not None:
                await self.session.delete(existing_like)
                await self.session.execute(
                    update(Post)
                    .where(Post.id == post_id)
                    .values(likes_count=func.greatest(Post.likes_count - 1, 0))
                )
                liked = False
            else:
                self.session.add(PostLike(user_id=user_id, post_id=post_id))
                await self.session.execute(
                    update(Post)
                    .where(Post.id == post_id)
                    .values(likes_count=Post.likes_count + 1)
                )
                liked = True

            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

        return liked

LikeRepoDep = Annotated[LikeRepository, Depends()]
