from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

class UserSchema(BaseModel):
    username : str = Field(min_length=3, max_length=32)
    name : str = Field(min_length=3, max_length=32)
    surname : str = Field(min_length=3, max_length=32)
    email: EmailStr = Field(max_length=32)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        email_lower = value.lower()

        if not email_lower.startswith("rct."):
            raise ValueError("Почта должна начинаться с 'rct.'")

        if not email_lower.endswith("@bsu.by"):
            raise ValueError("Разрешена регистрация только с доменом '@bsu.by'")

        return email_lower
                                       
class UserAddScheme(UserSchema):
    password : str = Field(min_length=8, max_length=32)

class UserReadScheme(UserSchema):
    id: int
    role: str
       
class UserLoginScheme(BaseModel):
    username : str = Field(min_length=3, max_length=32)
    password : str = Field(min_length=8, max_length=32)


class ChangePasswordScheme(BaseModel):
    old_password: str = Field(min_length=8, max_length=32)
    new_password: str = Field(min_length=8, max_length=32)


class ChangeNameScheme(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=3, max_length=32)


class ChangeSurnameScheme(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    surname: str = Field(min_length=3, max_length=32)


class UserMeScheme(BaseModel):
    id: int
    username: str
    name: str
    surname: str
    email: str
    role: str
    avatar_url: str | None = None


class ResendVerificationScheme(BaseModel):
    email: EmailStr

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()

 