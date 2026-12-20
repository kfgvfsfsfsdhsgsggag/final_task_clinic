import asyncio

from app.core.config import settings
from app.core.database import engine, session_factory
from app.enums import UserRole
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate
from app.services.auth import AuthService


async def main():
    async with session_factory.begin() as db:
        users = UserRepository(db)
        if not await users.lock_admins():
            auth = AuthService(users, RefreshTokenRepository(db))
            await auth.register(
                UserCreate(
                    name="Admin", email=settings.admin_email, password=settings.admin_password
                ),
                UserRole.ADMIN,
            )
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
