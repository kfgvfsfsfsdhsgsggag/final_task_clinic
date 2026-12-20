from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.dependencies.services import get_auth_service
from app.enums import UserRole
from app.exceptions.errors import Forbidden, Unauthorized
from app.models import User
from app.services.auth import AuthService


async def current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(HTTPBearer(auto_error=False)),
    service: AuthService = Depends(get_auth_service),
) -> User:
    if not credentials:
        raise Unauthorized()
    return await service.current_user(credentials.credentials)


CurrentUser = Annotated[User, Depends(current_user)]


async def require_admin(user: CurrentUser) -> None:
    if user.role != UserRole.ADMIN:
        raise Forbidden()
