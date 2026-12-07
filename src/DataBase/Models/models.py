from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker,AsyncSession
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String,DateTime,BigInteger,ForeignKey,Boolean,func
from datetime import datetime
from fastapi import Depends
from typing import Annotated
import os 
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("DB_URL")
engine = create_async_engine(URL)

new_session = async_sessionmaker(engine,expire_on_commit=False)

async def get_session():
    async with new_session() as session:
        yield session

SessionDep = Annotated[AsyncSession,Depends(get_session)]        

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "user"

    id : Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True,index=True)
    name: Mapped[str] = mapped_column(String(length=32))
    surname : Mapped[str] = mapped_column(String(length=32))
    email: Mapped[str] = mapped_column(String(length=32),unique=True)
    role: Mapped[str] = mapped_column(String(length=16),default="user")
    password_hash: Mapped[str] = mapped_column(String(length=128))
    is_verified: Mapped[bool] = mapped_column(default=False)

class Post(Base):
    __tablename__ = "post"

    id : Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger,ForeignKey("user.id",ondelete="CASCADE"),index=True) 
    name :  Mapped[str] = mapped_column(String(length=32))
    description : Mapped[str] = mapped_column(String(length=128))
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())

class Tag(Base):
    __tablename__ = "tag"

    id : Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True,index=True)
    usage_count: Mapped[int] = mapped_column(BigInteger)
    is_banned: Mapped[bool] = mapped_column(Boolean,default=0)

class PostAndTags(Base):
    __tablename__ = "post_and_tags"
    id : Mapped[int] = mapped_column(primary_key=True)   
    tag_id: Mapped[int] = mapped_column(BigInteger,ForeignKey("tag.id",ondelete="CASCADE"),index=True) 
    post_id: Mapped[int] = mapped_column(BigInteger,ForeignKey("post.id",ondelete="CASCADE"),index=True)    

async def create_db():
    async with engine.begin() as connection:
        # await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)
