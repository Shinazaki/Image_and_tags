from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, select

from models.models import PostAndTags, Tag
from repositories.base import BaseRepository


class TagRepository(BaseRepository):

    async def get_by_id(self, tag_id: int) -> Tag | None:
        query = select(Tag).where(Tag.id == tag_id)
        return await self.session.scalar(query)

    async def get_by_name(self, name: str) -> Tag | None:
        query = select(Tag).where(Tag.name == name)
        return await self.session.scalar(query)

    async def get_by_names(self, names: list[str]) -> list[Tag]:
        if not names:
            return []
        query = select(Tag).where(Tag.name.in_(names))
        return list(await self.session.scalars(query))

    async def create_many(self, names: list[str]) -> list[Tag]:
        tags = [Tag(name=name, usage_count=0) for name in names]
        self.session.add_all(tags)
        await self.session.flush()
        return tags

    async def list_tags(
        self,
        search: str | None,
        page: int,
        limit: int,
        is_banned: bool | None = False,
    ) -> tuple[list[Tag], int]:
        conditions = []
        if is_banned is not None:
            conditions.append(Tag.is_banned.is_(is_banned))
        if search:
            conditions.append(Tag.name.ilike(f"%{search}%"))

        count_query = select(func.count(Tag.id)).where(*conditions)
        total = await self.session.scalar(count_query)

        items_query = (
            select(Tag)
            .where(*conditions)
            .order_by(Tag.usage_count.desc(), Tag.name.asc())
            .offset((page - 1) * limit)
            .limit(limit)
        )
        items = list(await self.session.scalars(items_query))
        return items, total or 0

    async def set_banned(self, tag: Tag, is_banned: bool) -> Tag:
        tag.is_banned = is_banned
        await self.session.commit()
        await self.session.refresh(tag)
        return tag

    async def rename(self, tag: Tag, new_name: str) -> Tag:
        tag.name = new_name
        await self.session.commit()
        await self.session.refresh(tag)
        return tag

    async def delete(self, tag: Tag) -> None:
        await self.session.delete(tag)
        await self.session.commit()

    async def merge_tags(self, source_tag: Tag, target_tag: Tag) -> Tag:
        source_post_ids = set(
            await self.session.scalars(
                select(PostAndTags.post_id).where(PostAndTags.tag_id == source_tag.id)
            )
        )
        target_post_ids = set(
            await self.session.scalars(
                select(PostAndTags.post_id).where(PostAndTags.tag_id == target_tag.id)
            )
        )

        for post_id in source_post_ids - target_post_ids:
            self.session.add(PostAndTags(post_id=post_id, tag_id=target_tag.id))

        await self.session.delete(source_tag)
        await self.session.flush()

        actual_count = await self.session.scalar(
            select(func.count(PostAndTags.id)).where(PostAndTags.tag_id == target_tag.id)
        )
        target_tag.usage_count = actual_count or 0
        await self.session.commit()
        await self.session.refresh(target_tag)
        return target_tag


TagRepoDep = Annotated[TagRepository, Depends()]
