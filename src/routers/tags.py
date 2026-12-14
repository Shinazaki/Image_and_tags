from typing import Annotated

from fastapi import APIRouter, Query

from schemas.tag import TagListResponse
from services.tag import TagServiceDep

router = APIRouter(
    prefix="/tags",
    tags=["Tags"],
)


@router.get("", response_model=TagListResponse, summary="List or search tags")
async def list_tags(
    service: TagServiceDep,
    search: Annotated[str | None, Query(max_length=64)] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    return await service.list_tags(search=search, page=page, limit=limit)
