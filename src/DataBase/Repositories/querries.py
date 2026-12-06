from DataBase.Models.models import User,SessionDep
from typing import Annotated
from fastapi import Depends
from sqlalchemy import select,or_

class BaseRepository():
    def __init__(self,session:SessionDep):
        self.session = session

class UserRepository(BaseRepository):

    async def add_user(self,user:User):
        self.session.add(user)
        await self.session.commit()

    async def check_user_exists(self,email:str,username:str)-> User|None:
        querry = select(User).where(or_(User.email == email,User.username == username))
        return (await self.session.scalars(querry)).first()

    async def get_password_hash(self,username: str) -> str|None:
        querry = select(User.password_hash).where(User.username == username)
        return await self.session.scalar(querry)

UserRepoDep = Annotated[UserRepository,Depends()]    