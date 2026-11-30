from pydantic import BaseModel,Field,EmailStr

class UserSchema(BaseModel):
    nickname : str = Field(min_length=5, max_length=20)
    name : str
    surname : str
    course : int = Field(ge=1,le = 4)
    group : int = Field(ge=1,le = 100)

class AddUser(UserSchema):
    password : str = Field(min_length=8, max_length=32)

class GetUser(UserSchema):
    id : int = Field(ge=0)