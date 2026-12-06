from fastapi import APIRouter,HTTPException

from Schemas.UserScheme import UserAddScheme,UserLoginScheme
from DataBase.Models.models import User
from DataBase.Repositories.querries import UserRepoDep

from Dependencies.password_hash import hashing_password,verify_password

router = APIRouter(
    prefix="/auth",
    tags=["Users"],
)

@router.post("/register", summary="Registration")
async def registration(data : UserAddScheme,repo:UserRepoDep):
    user = await repo.check_user_exists(data.email,data.username)
    if user:
        if user.username == data.username:
            raise HTTPException(status_code=409,detail="Username already exists")
        raise HTTPException(status_code=409,detail="Email already exists")    
    new_user = User(
        username = data.username,
        name = data.name,
        surname = data.surname,
        email = data.email,
        password_hash = hashing_password(data.password)
    )
    await repo.add_user(new_user)
    return({"Success" : True})

@router.post("/login", summary="Login")
async def login(data: UserLoginScheme,repo:UserRepoDep):
    hash = await repo.get_password_hash(data.username)
    if not hash:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    if verify_password(data.password,hash):
        return {"JWT": "exists"}
    raise HTTPException(status_code=401,detail="Wrong username or password")
    
