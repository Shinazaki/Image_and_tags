from datetime import datetime

from pydantic import BaseModel, ConfigDict

from schemas.tag import TagReadSchema


class PostAuthorSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str


class PostReadSchema(BaseModel):
    id: int
    name: str
    description: str | None
    image_url: str
    created_at: datetime
    author: PostAuthorSchema
    tags: list[TagReadSchema]


class PaginatedPostsSchema(BaseModel):
    items: list[PostReadSchema]
    total: int
    page: int
    limit: int
    pages: int
