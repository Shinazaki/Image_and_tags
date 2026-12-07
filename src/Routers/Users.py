from fastapi import APIRouter,HTTPException,BackgroundTasks

from Schemas.UserScheme import UserAddScheme,UserLoginScheme
from DataBase.Repositories.querries import UserRepoDep

from Utils.email_verification import create_token,decode_token
from Utils.mail import send_verification_email
from Utils.password_hash import hashing_password,verify_password

router = APIRouter(
    prefix="/auth",
    tags=["Auth"],
)

@router.post("/register", summary="Registration")
async def registration(data : UserAddScheme,repo:UserRepoDep, background:BackgroundTasks):
    user = await repo.check_user_exists(data.email,data.username)
    if user:
        if user.username == data.username:
            raise HTTPException(status_code=409,detail="Username already exists")
        raise HTTPException(status_code=409,detail="Email already exists")    
    await repo.add_user(data,hashing_password(data.password))
    token = create_token(data.email)
    background.add_task(send_verification_email,data.email,token)
    return {"message" : "Check your email to verificate account"}

@router.get("/register/verify", summary="Email verification")
async def verify_email(repo:UserRepoDep,token:str):
    email = decode_token(token)
    updated = await repo.change_verification_status(email)
    if not updated:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "Email successfully verified"}

@router.post("/login", summary="Login")
async def login(data: UserLoginScheme,repo:UserRepoDep):
    user = await repo.get_User(data.username)
    if not user:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    if verify_password(data.password,user.password_hash):
        if user.is_verified == False:
            raise HTTPException(status_code=403,detail="Email is not verified")
        return {"JWT": "exists"}
    raise HTTPException(status_code=401,detail="Wrong username or password")
    
