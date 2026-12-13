import math
from typing import Annotated

from fastapi import Depends, HTTPException

from repositories.tag import TagRepoDep
from schemas.tag import TagListResponse, TagReadSchema


class TagService:
    def __init__(self, tag_repo: TagRepoDep):
        self.tag_repo = tag_repo

    async def list_tags(
        self,
        search: str | None,
        page: int,
        limit: int,
        is_banned: bool | None = False,
    ) -> TagListResponse:
        normalized_search = search.strip().lower() if search else None
        items, total = await self.tag_repo.list_tags(
            search=normalized_search or None,
            page=page,
            limit=limit,
            is_banned=is_banned,
        )
        pages = math.ceil(total / limit) if total else 0
        return TagListResponse(
            items=[TagReadSchema.model_validate(tag) for tag in items],
            total=total,
            page=page,
            limit=limit,
            pages=pages,
        )

    async def set_tag_ban(self, tag_id: int, is_banned: bool) -> TagReadSchema:
        tag = await self.tag_repo.get_by_id(tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="Tag not found")
        updated = await self.tag_repo.set_banned(tag, is_banned)
        return TagReadSchema.model_validate(updated)

    async def rename_tag(self, tag_id: int, raw_name: str) -> TagReadSchema:
        new_name = raw_name.strip().lstrip("#").lower()
        if not new_name or len(new_name) > 64:
            raise HTTPException(status_code=400, detail="Tag name must be between 1 and 64 characters")

        tag = await self.tag_repo.get_by_id(tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="Tag not found")

        if tag.name == new_name:
            return TagReadSchema.model_validate(tag)

        existing = await self.tag_repo.get_by_name(new_name)
        if existing:
            raise HTTPException(status_code=409, detail="Tag with this name already exists")

        updated = await self.tag_repo.rename(tag, new_name)
        return TagReadSchema.model_validate(updated)

    async def merge_tags(self, source_tag_id: int, target_tag_id: int) -> TagReadSchema:
        if source_tag_id == target_tag_id:
            raise HTTPException(status_code=400, detail="Source and target tags must be different")

        source_tag = await self.tag_repo.get_by_id(source_tag_id)
        if not source_tag:
            raise HTTPException(status_code=404, detail="Source tag not found")

        target_tag = await self.tag_repo.get_by_id(target_tag_id)
        if not target_tag:
            raise HTTPException(status_code=404, detail="Target tag not found")

        if target_tag.is_banned:
            raise HTTPException(status_code=400, detail="Cannot merge into a banned tag")

        merged = await self.tag_repo.merge_tags(source_tag, target_tag)
        return TagReadSchema.model_validate(merged)

    async def delete_tag(self, tag_id: int) -> dict:
        tag = await self.tag_repo.get_by_id(tag_id)
        if not tag:
            raise HTTPException(status_code=404, detail="Tag not found")
        await self.tag_repo.delete(tag)
        return {"message": "Tag deleted"}


TagServiceDep = Annotated[TagService, Depends()]
