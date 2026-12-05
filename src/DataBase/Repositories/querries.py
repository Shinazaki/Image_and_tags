from DataBase.Models.models import new_session,User
from sqlalchemy import select

async def get_email(value:str) -> str|None:
    async with new_session() as session:
        querry = select(User.email).where(User.email == value)
        return await session.scalar(querry)

async def get_username(value:str) -> str|None:
    async with new_session() as session:
        querry = select(User.username).where(User.username == value)
        return await session.scalar(querry)    

async def get_hash(username: str) -> str|None:
    async with new_session() as session:
        querry = select(User.password_hash).where(User.username == username)
        return await session.scalar(querry)