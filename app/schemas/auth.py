from typing import Annotated

from pydantic import AfterValidator, BaseModel, EmailStr, Field, field_validator

from app.schemas.common import Input


def check_password(value: str) -> str:
    if len(value.encode()) > 72:
        raise ValueError("Password exceeds 72 bytes")
    return value


Password = Annotated[str, Field(min_length=8), AfterValidator(check_password)]


class LoginRequest(Input):
    email: EmailStr = Field(max_length=254)
    password: Password

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()


class RefreshRequest(Input):
    refresh_token: str = Field(min_length=1, max_length=256)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
