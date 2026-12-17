from typing import Annotated

from fastapi import Depends
from sqlalchemy import and_, func, select
from sqlalchemy.orm import selectinload

from models.models import Post, Tag
from repositories.base import BaseRepository


class PostRepository(BaseRepository):

    async def create_post(
        self,
        user_id: int,
        name: str,
        description: str | None,
        image_key: str,
        tags: list[Tag],
    ) -> Post:
        post = Post(
            user_id=user_id,
            name=name,
            description=description,
            image_key=image_key,
            tags=tags,
        )
        for tag in tags:
            tag.usage_count = (tag.usage_count or 0) + 1

        self.session.add(post)
        await self.session.commit()
        created = await self.get_by_id(post.id)
        return created if created is not None else post

    async def get_by_id(self, post_id: int) -> Post | None:
        query = (
            select(Post)
            .options(selectinload(Post.tags), selectinload(Post.author))
            .where(Post.id == post_id)
        )
        return await self.session.scalar(query)

    async def get_feed(
        self,
        page: int,
        limit: int,
        tags: list[str] | None = None,
        search: str | None = None,
        sort: str = "new"
    ) -> tuple[list[Post], int]:
        conditions = []
        if tags:
            conditions.append(
                Post.tags.any(and_(Tag.name.in_(tags), Tag.is_banned.is_(False)))
            )
        if search:
            conditions.append(Post.name.ilike(f"%{search}%"))

        count_query = select(func.count(Post.id)).where(*conditions)
        total = await self.session.scalar(count_query)

        order_by_map = {
        "new": (Post.created_at.desc(), Post.id.desc()),
        "old": (Post.created_at.asc(), Post.id.asc()),
        }
        order_by = order_by_map.get(sort, order_by_map["new"])

        items_query = (
            select(Post)
            .options(selectinload(Post.tags), selectinload(Post.author))
            .where(*conditions)
            .order_by(*order_by)
            .offset((page - 1) * limit)
            .limit(limit)
        )
        items = list(await self.session.scalars(items_query))
        return items, total or 0

    async def delete_post(self, post: Post) -> None:
        for tag in post.tags:
            tag.usage_count = max(0, (tag.usage_count or 0) - 1)

        await self.session.delete(post)
        await self.session.commit()


PostRepoDep = Annotated[PostRepository, Depends()]
