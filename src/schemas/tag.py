from pydantic import BaseModel, ConfigDict, Field


class TagShortSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class TagReadSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    usage_count: int
    is_banned: bool


class TagListResponse(BaseModel):
    items: list[TagReadSchema]
    total: int
    page: int
    limit: int
    pages: int


class TagBanSchema(BaseModel):
    is_banned: bool


class TagRenameSchema(BaseModel):
    name: str = Field(min_length=1, max_length=64)
