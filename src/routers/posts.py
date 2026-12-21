from typing import Annotated, Literal

from fastapi import APIRouter, Form, Query, UploadFile

from dependencies.auth import CurrentUserDep, OptionalCurrentUserDep
from schemas.like import PostLikeResponseSchema
from schemas.post import PaginatedPostsSchema, PostFeedItemSchema, PostReadSchema, UserPostsSchema
from services.like import LikeServiceDep
from services.post import PostServiceDep

router = APIRouter(
    prefix="/posts",
    tags=["Posts"],
)


@router.post("", status_code=201, response_model=PostReadSchema, summary="Create post")
async def create_post(
    name: Annotated[str, Form(min_length=1, max_length=128)],
    tags: Annotated[list[str], Form()],
    image: UploadFile,
    current_user: CurrentUserDep,
    service: PostServiceDep,
    description: Annotated[str | None, Form(max_length=512)] = None,
):
    return await service.create_post(
        current_user=current_user,
        name=name,
        description=description,
        raw_tags=tags,
        image=image,
    )


@router.get("", response_model=PaginatedPostsSchema, summary="Get posts feed or search by title and tags")
async def get_posts(
    service: PostServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    q: Annotated[str | None, Query(max_length=128)] = None,
    sort: Annotated[Literal["new", "old", "likes"], Query()] = "new",
):
    return await service.get_feed(
        page=page,
        limit=limit,
        search=q,
        sort=sort,
    )


@router.get("/random", response_model=list[PostFeedItemSchema], summary="Get random posts")
async def get_random_posts(
    service: PostServiceDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
):
    return await service.get_random_posts(limit=limit)


@router.get("/user/{username}", response_model=UserPostsSchema, summary="Get posts by username")
async def get_user_posts(
    username: str,
    service: PostServiceDep,
    page: Annotated[int, Query(ge=1)] = 1,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    sort: Annotated[Literal["new", "old"], Query()] = "new",
):
    return await service.get_user_posts(
        username=username,
        page=page,
        limit=limit,
        sort=sort,
    )


@router.get("/{post_id}", response_model=PostReadSchema, summary="Get post by ID")
async def get_post(
    post_id: int,
    service: PostServiceDep,
    current_user: OptionalCurrentUserDep,
):
    return await service.get_post(post_id, current_user=current_user)


@router.post("/{post_id}/like", response_model=PostLikeResponseSchema, summary="Toggle like on post")
async def toggle_like(post_id: int, current_user: CurrentUserDep, service: LikeServiceDep):
    return await service.toggle_like(post_id=post_id, current_user=current_user)


@router.delete("/{post_id}", summary="Delete post")
async def delete_post(post_id: int, current_user: CurrentUserDep, service: PostServiceDep):
    return await service.delete_post(post_id, current_user)
