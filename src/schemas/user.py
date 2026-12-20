import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

USERNAME_PATTERN = re.compile(r"^[a-zA-Zа-яА-ЯёЁ0-9_]+$")

class UserSchema(BaseModel):
    username : str = Field(min_length=3, max_length=32)
    name : str = Field(min_length=3, max_length=32)
    surname : str = Field(min_length=3, max_length=32)
    email: EmailStr = Field(max_length=32)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        if not USERNAME_PATTERN.fullmatch(value):
            raise ValueError(
                "Юзернейм может содержать только буквы (латиница/кириллица), цифры и '_'"
            )
        return value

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


class UpdateProfileScheme(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=3, max_length=32)
    surname: str | None = Field(default=None, min_length=3, max_length=32)

    @model_validator(mode="after")
    def check_at_least_one_field(self) -> "UpdateProfileScheme":
        if self.name is None and self.surname is None:
            raise ValueError("At least one field (name or surname) must be provided")
        return self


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

 