from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository


def get_user_repository(db: AsyncSession = Depends(get_db, scope="function")) -> UserRepository:
    return UserRepository(db)


def get_refresh_token_repository(
    db: AsyncSession = Depends(get_db, scope="function"),
) -> RefreshTokenRepository:
    return RefreshTokenRepository(db)
