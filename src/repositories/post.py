from typing import Annotated

from fastapi import Depends
from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import selectinload

from models.models import Post, Tag
from repositories.base import BaseRepository


TITLE_SIMILARITY_THRESHOLD = 0.35
TAG_SIMILARITY_THRESHOLD = 0.3
MIN_FUZZY_LENGTH = 3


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
        search: str | None = None,
        tag_tokens: list[str] | None = None,
        sort: str = "new",
    ) -> tuple[list[Post], int]:
        conditions = []
        search_clauses = []
        if search:
            search_clauses.append(Post.name.ilike(f"%{search}%"))
            if len(search) >= MIN_FUZZY_LENGTH:
                search_clauses.append(
                    func.word_similarity(search, Post.name) > TITLE_SIMILARITY_THRESHOLD
                )
        if tag_tokens:
            tag_match_clauses = [Tag.name.in_(tag_tokens)]
            for token in tag_tokens:
                if len(token) >= MIN_FUZZY_LENGTH:
                    tag_match_clauses.append(
                        func.similarity(Tag.name, token) > TAG_SIMILARITY_THRESHOLD
                    )
            search_clauses.append(
                Post.tags.any(and_(Tag.is_banned.is_(False), or_(*tag_match_clauses)))
            )
        if search_clauses:
            conditions.append(or_(*search_clauses))

        count_query = select(func.count(Post.id)).where(*conditions)
        total = await self.session.scalar(count_query)

        order_by_map = {
            "new": (Post.created_at.desc(), Post.id.desc()),
            "old": (Post.created_at.asc(), Post.id.asc()),
            "likes": (Post.likes_count.desc(), Post.id.desc()),

        }
        order_columns = []
        if search:
            order_columns.append(func.word_similarity(search, Post.name).desc())
        order_columns.extend(order_by_map.get(sort, order_by_map["new"]))

        items_query = (
            select(Post)
            .options(selectinload(Post.tags), selectinload(Post.author))
            .where(*conditions)
            .order_by(*order_columns)
            .offset((page - 1) * limit)
            .limit(limit)
        )
        items = list(await self.session.scalars(items_query))
        return items, total or 0

    async def get_by_user_id(
        self,
        user_id: int,
        page: int,
        limit: int,
        sort: str = "new",
    ) -> tuple[list[Post], int]:
        count_query = select(func.count(Post.id)).where(Post.user_id == user_id)
        total = await self.session.scalar(count_query)

        order_by_map = {
            "new": (Post.created_at.desc(), Post.id.desc()),
            "old": (Post.created_at.asc(), Post.id.asc()),
        }
        order_columns = order_by_map.get(sort, order_by_map["new"])

        items_query = (
            select(Post)
            .options(selectinload(Post.tags), selectinload(Post.author))
            .where(Post.user_id == user_id)
            .order_by(*order_columns)
            .offset((page - 1) * limit)
            .limit(limit)
        )
        items = list(await self.session.scalars(items_query))
        return items, total or 0

    async def get_random(self, limit: int) -> list[Post]:
        query = (
            select(Post)
            .options(selectinload(Post.tags), selectinload(Post.author))
            .order_by(func.random())
            .limit(limit)
        )
        return list(await self.session.scalars(query))

    async def get_likes_count(self, post_id: int) -> int:
        query = select(Post.likes_count).where(Post.id == post_id)
        return await self.session.scalar(query) or 0

    async def delete_post(self, post: Post) -> None:
        for tag in post.tags:
            tag.usage_count = max(0, (tag.usage_count or 0) - 1)

        await self.session.delete(post)
        await self.session.commit()


PostRepoDep = Annotated[PostRepository, Depends()]
