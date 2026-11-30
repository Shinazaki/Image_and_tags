from fastapi import APIRouter
from Models.test import users

from Schemas.UserScheme import AddUser, GetUser

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.post("/register", summary="Registration")
async def registr(user : AddUser):
    users.append({
        "id" : len(users)+1,
        "username" : user.nickname,
        "name" : user.name,
        "surname" : user.surname,
        "course" : user.course,
        "group" : user.group,
        "password" : user.password
    })
    return({"success" : True})