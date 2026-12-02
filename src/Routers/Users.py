from fastapi import APIRouter,HTTPException,Depends
users = []

from Schemas.UserScheme import UserAddScheme,UserGetScheme

from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession
from DataBase.Models.models import get_session

SessionDep = Annotated[AsyncSession,Depends(get_session)]

router = APIRouter(
    prefix="/auth",
    tags=["Users"],
)

@router.post("/register", summary="Registration")
async def registr(user : UserAddScheme):
    users.append({
        "id" : len(users)+1,
        "username" : user.username,
        "name" : user.name,
        "surname" : user.surname,
        "password" : user.password
    })
    return({"success" : True})

@router.get("/user/{user_id}",summary="Get user")
async def get_user(user_id : int):
    for user in users:
        if user["id"] == user_id:
            return user
    raise HTTPException(status_code=404,detail="User not found")    