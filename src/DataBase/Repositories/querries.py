from DataBase.Models.models import User,SessionDep
from Schemas.UserScheme import UserAddScheme
from typing import Annotated
from fastapi import Depends
from sqlalchemy import select,or_

class BaseRepository():
    def __init__(self,session:SessionDep):
        self.session = session

class UserRepository(BaseRepository):

    async def add_user(self,data:UserAddScheme,hashed_password : str):
        user = User(
        username = data.username,
        name = data.name,
        surname = data.surname,
        email = data.email,
        password_hash = hashed_password
    )        
        self.session.add(user)
        await self.session.commit()

    async def check_user_exists(self,email:str,username:str)-> User|None:
        querry = select(User).where(or_(User.email == email,User.username == username))
        return (await self.session.scalars(querry)).first()

    async def get_User(self,username: str) -> str|None:
        querry = select(User).where(User.username == username)
        return await self.session.scalar(querry)

    async def change_verification_status(self,email:str):
        user = await self.session.scalar(select(User).where(User.email == email))
        if not user:
            return False
        user.is_verified = True
        await self.session.commit()
        return True

UserRepoDep = Annotated[UserRepository,Depends()]    