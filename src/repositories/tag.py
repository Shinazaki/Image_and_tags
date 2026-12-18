from typing import Annotated

from fastapi import Depends
from sqlalchemy import func, or_, select

from models.models import Tag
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
            if len(search) >= 3:
                conditions.append(
                    or_(Tag.name.ilike(f"%{search}%"), func.similarity(Tag.name, search) > 0.3)
                )
            else:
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


TagRepoDep = Annotated[TagRepository, Depends()]
