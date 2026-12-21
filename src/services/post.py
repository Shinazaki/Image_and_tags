import re
from typing import Annotated

from fastapi import Depends, HTTPException, UploadFile

from database.minio import StorageDep
from models.models import Post, User
from repositories.like import LikeRepoDep
from repositories.post import PostRepoDep
from repositories.tag import TagRepoDep
from repositories.user import UserRepoDep
from schemas.post import (
    PaginatedPostsSchema,
    PostAuthorSchema,
    PostDetailAuthorSchema,
    PostFeedItemSchema,
    PostReadSchema,
    UserPostsSchema,
)
from schemas.tag import TagShortSchema
from utils.image import MAX_POST_IMAGE_SIZE, read_and_validate_image

MAX_TAGS_PER_POST = 20
MAX_TAG_LENGTH = 64


def normalize_tags(raw_tags: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for entry in raw_tags:
        for part in entry.split(","):
            cleaned = re.sub(r"\s+", " ", part.strip().lstrip("#").strip()).lower()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                result.append(cleaned)
    return result


class PostService:
    def __init__(
        self,
        post_repo: PostRepoDep,
        tag_repo: TagRepoDep,
        user_repo: UserRepoDep,
        storage: StorageDep,
        like_repo: LikeRepoDep,
    ):
        self.post_repo = post_repo
        self.tag_repo = tag_repo
        self.user_repo = user_repo
        self.storage = storage
        self.like_repo = like_repo

    def _to_read_schema(
        self,
        post: Post,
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
                name=post.author.name,
                surname=post.author.surname,
                avatar_url=avatar_url,
            ),
            tags=[TagShortSchema.model_validate(tag) for tag in post.tags if not tag.is_banned],
            likes_count=getattr(post, "likes_count", 0) or 0,
            is_liked=is_liked,
        )

    def _to_feed_item_schema(self, post: Post) -> PostFeedItemSchema:
        return PostFeedItemSchema(
            id=post.id,
            name=post.name,
            image_url=self.storage.get_image_url(post.image_key),
            author=PostAuthorSchema.model_validate(post.author),
            tags=[TagShortSchema.model_validate(tag) for tag in post.tags if not tag.is_banned],
            likes_count=getattr(post, "likes_count", 0) or 0,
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
        search: str | None = None,
        sort: str = "new",
    ) -> PaginatedPostsSchema:
        cleaned_search = search.strip() if search else None
        if cleaned_search == "":
            cleaned_search = None

        tag_tokens: list[str] | None = None
        if cleaned_search:
            tag_tokens = [
                tag for tag in normalize_tags([cleaned_search]) if len(tag) <= MAX_TAG_LENGTH
            ][:MAX_TAGS_PER_POST]

        posts, total = await self.post_repo.get_feed(
            page=page,
            limit=limit,
            search=cleaned_search,
            tag_tokens=tag_tokens or None,
            sort=sort,
        )
        return PaginatedPostsSchema(
            items=[self._to_feed_item_schema(post) for post in posts],
            total=total,
        )

    async def get_user_posts(
        self,
        username: str,
        page: int,
        limit: int,
        sort: str = "new",
    ) -> UserPostsSchema:
        user = await self.user_repo.get_user(username)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        posts, total = await self.post_repo.get_by_user_id(
            user_id=user.id,
            page=page,
            limit=limit,
            sort=sort,
        )
        avatar_url = self.storage.get_image_url(user.avatar_key) if user.avatar_key else None
        return UserPostsSchema(
            user=PostDetailAuthorSchema(
                id=user.id,
                username=user.username,
                name=user.name,
                surname=user.surname,
                avatar_url=avatar_url,
            ),
            items=[self._to_feed_item_schema(post) for post in posts],
            total=total,
        )

    async def get_random_posts(self, limit: int) -> list[PostFeedItemSchema]:
        posts = await self.post_repo.get_random(limit=limit)
        return [self._to_feed_item_schema(post) for post in posts]

    async def get_post(
        self,
        post_id: int,
        current_user: User | None = None,
    ) -> PostReadSchema:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise HTTPException(status_code=404, detail="Post not found")

        is_liked = False
        if current_user:
            is_liked = await self.like_repo.get_like(current_user.id, post_id) is not None
        return self._to_read_schema(post, is_liked=is_liked)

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
