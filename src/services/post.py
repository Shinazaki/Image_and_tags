import re
from typing import Annotated

from fastapi import Depends, HTTPException, UploadFile

from database.minio import StorageDep
from models.models import Post, User
from repositories.like import LikeRepoDep
from repositories.post import PostRepoDep
from repositories.tag import TagRepoDep
from schemas.post import (
    PaginatedPostsSchema,
    PostAuthorSchema,
    PostDetailAuthorSchema,
    PostFeedItemSchema,
    PostReadSchema,
)
from schemas.tag import TagShortSchema
from utils.image import MAX_POST_IMAGE_SIZE, read_and_validate_image

MAX_TAGS_PER_POST = 20
MAX_TAG_LENGTH = 64


def normalize_tags(raw_tags: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for entry in raw_tags:
        for part in re.split(r"[,\s]+", entry):
            cleaned = part.strip().lstrip("#").lower()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                result.append(cleaned)
    return result


class PostService:
    def __init__(
        self,
        post_repo: PostRepoDep,
        tag_repo: TagRepoDep,
        storage: StorageDep,
        like_repo: LikeRepoDep,
    ):
        self.post_repo = post_repo
        self.tag_repo = tag_repo
        self.storage = storage
        self.like_repo = like_repo

    def _to_read_schema(
        self,
        post: Post,
        likes_count: int = 0,
        is_liked: bool = False,
    ) -> PostReadSchema:
        avatar_url = (
            self.storage.get_image_url(post.author.avatar_key)
            if post.author.avatar_key
            else None
        )
        return PostReadSchema(
            id=post.id,
            name=post.name,
            description=post.description,
            image_url=self.storage.get_image_url(post.image_key),
            created_at=post.created_at,
            author=PostDetailAuthorSchema(
                id=post.author.id,
                username=post.author.username,
                avatar_url=avatar_url,
            ),
            tags=[TagShortSchema.model_validate(tag) for tag in post.tags if not tag.is_banned],
            likes_count=likes_count,
            is_liked=is_liked,
        )

    def _to_feed_item_schema(
        self,
        post: Post,
        likes_count: int = 0,
        is_liked: bool = False,
    ) -> PostFeedItemSchema:
        return PostFeedItemSchema(
            id=post.id,
            name=post.name,
            image_url=self.storage.get_image_url(post.image_key),
            author=PostAuthorSchema.model_validate(post.author),
            tags=[TagShortSchema.model_validate(tag) for tag in post.tags if not tag.is_banned],
            likes_count=likes_count,
            is_liked=is_liked,
        )

    async def create_post(
        self,
        current_user: User,
        name: str,
        description: str | None,
        raw_tags: list[str],
        image: UploadFile,
    ) -> PostReadSchema:
        cleaned_name = name.strip()
        if not cleaned_name or len(cleaned_name) > 128:
            raise HTTPException(status_code=400, detail="Post name must be between 1 and 128 characters")

        cleaned_description = description.strip() if description else None
        if cleaned_description == "":
            cleaned_description = None
        if cleaned_description and len(cleaned_description) > 512:
            raise HTTPException(status_code=400, detail="Description must be at most 512 characters")

        tags = normalize_tags(raw_tags)
        if not tags:
            raise HTTPException(status_code=400, detail="At least one valid tag is required")
        if len(tags) > MAX_TAGS_PER_POST:
            raise HTTPException(status_code=400, detail=f"At most {MAX_TAGS_PER_POST} tags are allowed")
        for tag_name in tags:
            if len(tag_name) > 64:
                raise HTTPException(status_code=400, detail=f"Tag '{tag_name}' exceeds 64 characters")

        content, ext = await read_and_validate_image(image, max_size=MAX_POST_IMAGE_SIZE)

        existing_tags = await self.tag_repo.get_by_names(tags)
        banned_names = [tag.name for tag in existing_tags if tag.is_banned]
        if banned_names:
            raise HTTPException(
                status_code=400,
                detail=f"Banned tags are not allowed: {', '.join(banned_names)}",
            )

        image_key = await self.storage.upload_image(content, image.content_type, ext)

        try:
            existing_by_name = {tag.name: tag for tag in existing_tags}
            missing_names = [tag_name for tag_name in tags if tag_name not in existing_by_name]
            new_tags = await self.tag_repo.create_many(missing_names) if missing_names else []
            new_by_name = {tag.name: tag for tag in new_tags}
            all_tags = [existing_by_name.get(tag_name) or new_by_name[tag_name] for tag_name in tags]

            post = await self.post_repo.create_post(
                user_id=current_user.id,
                name=cleaned_name,
                description=cleaned_description,
                image_key=image_key,
                tags=all_tags,
            )
        except Exception:
            await self.post_repo.session.rollback()
            await self.storage.delete_image(image_key)
            raise

        return self._to_read_schema(post)

    async def get_feed(
        self,
        page: int,
        limit: int,
        raw_tags: list[str] | None = None,
        search: str | None = None,
        sort: str = "new",
    ) -> PaginatedPostsSchema:
        normalized_tags: list[str] | None = None
        if raw_tags is not None:
            normalized_tags = [
                tag for tag in normalize_tags(raw_tags) if len(tag) <= MAX_TAG_LENGTH
            ][:MAX_TAGS_PER_POST]
            if not normalized_tags:
                return PaginatedPostsSchema(items=[], total=0)

        cleaned_search = search.strip() if search else None
        if cleaned_search == "":
            cleaned_search = None

        posts, total = await self.post_repo.get_feed(
            page=page,
            limit=limit,
            tags=normalized_tags,
            search=cleaned_search,
            sort=sort,
        )

        post_ids = [post.id for post in posts]
        likes_counts = (
            await self.like_repo.get_counts_for_posts(post_ids) if post_ids else {}
        )

        return PaginatedPostsSchema(
            items=[
                self._to_feed_item_schema(
                    post,
                    likes_count=likes_counts.get(post.id, 0),
                )
                for post in posts
            ],
            total=total,
        )

    async def get_post(
        self,
        post_id: int,
        current_user: User | None = None,
    ) -> PostReadSchema:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        likes_count = await self.like_repo.count_for_post(post_id)
        is_liked = False
        if current_user:
            is_liked = (
                await self.like_repo.get_like(current_user.id, post_id) is not None
            )

        return self._to_read_schema(
            post,
            likes_count=likes_count,
            is_liked=is_liked,
        )

    async def delete_post(self, post_id: int, current_user: User) -> dict:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")
        if post.user_id != current_user.id and current_user.role != "admin":
            raise HTTPException(status_code=403, detail="Not enough permissions to delete this post")

        image_key = post.image_key
        await self.post_repo.delete_post(post)
        await self.storage.delete_image(image_key)
        return {"message": "Post deleted"}


PostServiceDep = Annotated[PostService, Depends()]
