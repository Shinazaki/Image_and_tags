from datetime import datetime

from pydantic import BaseModel, ConfigDict

from schemas.tag import TagShortSchema


class PostAuthorSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class PostDetailAuthorSchema(PostAuthorSchema):
    avatar_url: str | None = None
    username: str
    name: str
    surname: str


class PostReadSchema(BaseModel):
    id: int
    name: str
    description: str | None
    image_url: str
    created_at: datetime
    author: PostDetailAuthorSchema
    tags: list[TagShortSchema]
    likes_count: int = 0
    is_liked: bool = False


class PostFeedItemSchema(BaseModel):
    id: int
    name: str
    image_url: str
    author: PostAuthorSchema
    tags: list[TagShortSchema]
    likes_count: int = 0


class PaginatedPostsSchema(BaseModel):
    items: list[PostFeedItemSchema]
    total: int


class UserPostsSchema(BaseModel):
    user: PostDetailAuthorSchema
    items: list[PostFeedItemSchema]
    total: int
