from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select, text

from models.models import PostLike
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
                text("SELECT pg_advisory_xact_lock(:user_id, :post_id)"),
                {"user_id": user_id, "post_id": post_id},
            )

            existing_like = await self.get_like(user_id, post_id)
            if existing_like is not None:
                await self.session.delete(existing_like)
                liked = False
            else:
                self.session.add(PostLike(user_id=user_id, post_id=post_id))
                liked = True

            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

        return liked

    async def count_for_post(self, post_id: int) -> int:
        query = select(func.count(PostLike.id)).where(PostLike.post_id == post_id)
        return await self.session.scalar(query) or 0

    async def get_liked_post_ids(self, user_id: int, post_ids: list[int]) -> set[int]:
        if not post_ids:
            return set()

        query = select(PostLike.post_id).where(
            PostLike.user_id == user_id,
            PostLike.post_id.in_(post_ids),
        )
        return set(await self.session.scalars(query))

    async def get_counts_for_posts(self, post_ids: list[int]) -> dict[int, int]:
        if not post_ids:
            return {}

        query = (
            select(PostLike.post_id, func.count(PostLike.id))
            .where(PostLike.post_id.in_(post_ids))
            .group_by(PostLike.post_id)
        )
        rows = await self.session.execute(query)
        return {post_id: count for post_id, count in rows.all()}


LikeRepoDep = Annotated[LikeRepository, Depends()]
