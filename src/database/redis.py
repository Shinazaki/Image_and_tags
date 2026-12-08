import os
from typing import Annotated
from fastapi import Depends
from redis.asyncio import Redis

redis_client = Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    db=0,
    decode_responses=True,
)

async def get_redis() -> Redis:
    return redis_client

RedisDep = Annotated[Redis, Depends(get_redis)]