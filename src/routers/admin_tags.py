from typing import Annotated

from fastapi import APIRouter, Depends, Query

from dependencies.auth import require_admin
from schemas.tag import (
    TagBanSchema,
    TagListResponse,
    TagMergeSchema,
    TagReadSchema,
    TagRenameSchema,
)
from services.tag import TagServiceDep

router = APIRouter(
    prefix="/admin/tags",
    tags=["Admin Tags"],
    dependencies=[Depends(require_admin)],
)


@router.get("", response_model=TagListResponse, summary="List or search all tags (admin)")
async def list_all_tags(
    service: TagServiceDep,
    search: Annotated[str | None, Query(max_length=64)] = None,
    is_banned: Annotated[bool | None, Query()] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await service.list_tags(
        search=search,
        page=page,
        limit=limit,
        is_banned=is_banned,
    )


@router.post("/merge", response_model=TagReadSchema, summary="Merge duplicate tag into target tag (admin)")
async def merge_tags(data: TagMergeSchema, service: TagServiceDep):
    return await service.merge_tags(data.source_tag_id, data.target_tag_id)


@router.patch("/{tag_id}/ban", response_model=TagReadSchema, summary="Ban or unban tag (admin)")
async def ban_tag(tag_id: int, data: TagBanSchema, service: TagServiceDep):
    return await service.set_tag_ban(tag_id, data.is_banned)


@router.patch("/{tag_id}", response_model=TagReadSchema, summary="Rename tag (admin)")
async def rename_tag(tag_id: int, data: TagRenameSchema, service: TagServiceDep):
    return await service.rename_tag(tag_id, data.name)


@router.delete("/{tag_id}", summary="Delete tag (admin)")
async def delete_tag(tag_id: int, service: TagServiceDep):
    return await service.delete_tag(tag_id)
