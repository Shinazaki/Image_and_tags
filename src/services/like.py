from typing import Annotated

from fastapi import Depends, HTTPException

from models.models import User
from repositories.like import LikeRepoDep
from repositories.post import PostRepoDep
from schemas.like import PostLikeResponseSchema


class LikeService:
    def __init__(self, like_repo: LikeRepoDep, post_repo: PostRepoDep):
        self.like_repo = like_repo
        self.post_repo = post_repo

    async def _build_response(self, post_id: int, liked: bool) -> PostLikeResponseSchema:
        likes_count = await self.post_repo.get_likes_count(post_id)
        return PostLikeResponseSchema(
            post_id=post_id,
            liked=liked,
            likes_count=likes_count,
        )

    async def toggle_like(self, post_id: int, current_user: User) -> PostLikeResponseSchema:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        liked = await self.like_repo.toggle_like(current_user.id, post_id)
        return await self._build_response(post_id, liked=liked)


LikeServiceDep = Annotated[LikeService, Depends()]
