from fastapi import APIRouter,HTTPException,Depends

from Schemas.UserScheme import UserAddScheme
from DataBase.Models.models import User,get_session
from DataBase.Repositories.querries import get_email,get_username

from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

SessionDep = Annotated[AsyncSession,Depends(get_session)]

router = APIRouter(
    prefix="/auth",
    tags=["Users"],
)

@router.post("/register", summary="Registration")
async def registr(data : UserAddScheme,session:SessionDep):
    if data.username == await get_username(data.username):
        raise HTTPException(status_code=409,detail="Username already exists")
    if data.email == await get_email(data.email):
        raise HTTPException(status_code=409,detail="Email already exists")    
    new_user = User(
        username = data.username,
        name = data.name,
        surname = data.surname,
        email = data.email,
        password_hash = data.password
    )
    session.add(new_user)
    await session.commit()
    return({"Success" : True})

@router.get("/user/{user_id}",summary="Get user")
async def get_user(user_id : int,session:SessionDep):
    result = await session.get(User,user_id)
    if result:
        return result
    raise HTTPException(status_code=404,detail="User not found")    