from fastapi import APIRouter,HTTPException,Depends

from Schemas.UserScheme import UserAddScheme,UserLoginScheme
from DataBase.Models.models import User,get_session
from DataBase.Repositories.querries import get_email,get_username,get_hash

from Dependencies.password_hash import hashing_password,verify_password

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
        password_hash = hashing_password(data.password)
    )
    session.add(new_user)
    await session.commit()
    return({"Success" : True})

@router.post("/login", summary="Login")
async def login(data: UserLoginScheme):
    hash = await get_hash(data.username)
    if not hash:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    if verify_password(data.password,hash):
        return {"JWT": "exists"}
    raise HTTPException(status_code=401,detail="Wrong username or password")
    
