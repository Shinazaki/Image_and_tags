from pydantic import BaseModel


class PostLikeResponseSchema(BaseModel):
    post_id: int
    liked: bool
    likes_count: int
