from pydantic import BaseModel,Field,EmailStr

class UserSchema(BaseModel):
    username : str = Field(min_length=3, max_length=32)
    name : str = Field(min_length=3, max_length=32)
    surname : str = Field(min_length=3, max_length=32)
    email: EmailStr
                                       
class AddUser(UserSchema):
    password : str = Field(min_length=8, max_length=32)

class GetUser(UserSchema):
    id : int = Field(ge=0)