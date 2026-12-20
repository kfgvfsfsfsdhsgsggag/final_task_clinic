from datetime import datetime

from pydantic import EmailStr, Field

from app.enums import UserRole
from app.schemas.auth import LoginRequest, Password
from app.schemas.common import Input, Name, Output


class UserCreate(LoginRequest):
    name: Name


class UserUpdate(Input):
    name: Name
    email: EmailStr = Field(max_length=254)
    role: UserRole | None = None


class PasswordChange(Input):
    current_password: Password
    new_password: Password


class UserResponse(Output):
    id: int
    name: str
    email: EmailStr = Field(max_length=254)
    role: UserRole
    created_at: datetime
