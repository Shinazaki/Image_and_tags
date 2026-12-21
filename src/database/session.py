import os
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

load_dotenv()
URL = os.getenv("DB_URL")
engine = create_async_engine(URL)

new_session = async_sessionmaker(engine, expire_on_commit=False)

async def get_session():
    async with new_session() as session:
        yield session

SessionDep = Annotated[AsyncSession, Depends(get_session)]

class Base(DeclarativeBase):
    pass

async def create_db():
    import models.models  # noqa: F401

    async with engine.begin() as connection:
        await connection.execute(text("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
        await connection.run_sync(Base.metadata.create_all)
        await connection.execute(
            text("CREATE INDEX IF NOT EXISTS ix_post_name_trgm ON post USING gin (name gin_trgm_ops)")
        )
        await connection.execute(
            text("CREATE INDEX IF NOT EXISTS ix_tag_name_trgm ON tag USING gin (name gin_trgm_ops)")
        )
        await connection.execute(
            text('ALTER TABLE "user" ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ NOT NULL DEFAULT now()')
        )
        await connection.execute(
            text('CREATE INDEX IF NOT EXISTS ix_user_created_at ON "user" (created_at)')
        )
        await connection.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_post_likes_count "
                "ON post (likes_count DESC, id DESC)"
            )
        )
        likes_count_column = await connection.execute(
            text(
                "SELECT 1 FROM information_schema.columns "
                "WHERE table_schema = current_schema() AND table_name = 'post' AND column_name = 'likes_count'"
            )
        )
        if likes_count_column.scalar() is None:
            old_likes_column = await connection.execute(
                text(
                    "SELECT 1 FROM information_schema.columns "
                    "WHERE table_schema = current_schema() AND table_name = 'post' AND column_name = 'likes'"
                )
            )
            if old_likes_column.scalar() is not None:
                await connection.execute(
                    text("ALTER TABLE post RENAME COLUMN likes TO likes_count")
                )
            else:
                await connection.execute(
                    text("ALTER TABLE post ADD COLUMN likes_count BIGINT NOT NULL DEFAULT 0")
                )
                await connection.execute(
                    text(
                        "UPDATE post p SET likes_count = ("
                        "SELECT COUNT(*) FROM post_like pl WHERE pl.post_id = p.id"
                        ")"
                    )
                )
