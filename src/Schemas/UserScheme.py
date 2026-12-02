from pydantic import BaseModel,EmailStr,Field,field_validator

class UserSchema(BaseModel):
    username : str = Field(min_length=3, max_length=32)
    name : str = Field(min_length=3, max_length=32)
    surname : str = Field(min_length=3, max_length=32)
    email: EmailStr

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        email_lower = value.lower()

        if not email_lower.startswith("rct._"):
            raise ValueError("Почта должна начинаться с 'rct._'")

        if not email_lower.endswith("@bsu.by"):
            raise ValueError("Разрешена регистрация только с доменом '@bsu.by'")

        return email_lower
                                       
class UserAddScheme(UserSchema):
    password : str = Field(min_length=8, max_length=32)

class UserGetScheme(UserSchema):
    id : int = Field(ge=0)