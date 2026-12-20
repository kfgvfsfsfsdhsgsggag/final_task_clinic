from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def save(self, token: RefreshToken) -> None:
        self.db.add(token)
        await self.db.flush()

    async def owner(self, digest: str) -> int | None:
        return await self.db.scalar(
            select(RefreshToken.user_id).where(RefreshToken.token_hash == digest)
        )

    async def consume(self, digest: str) -> RefreshToken | None:
        return await self.db.scalar(
            delete(RefreshToken)
            .where(RefreshToken.token_hash == digest)
            .returning(RefreshToken)
        )

    async def revoke_all(self, user_id: int) -> None:
        await self.db.execute(delete(RefreshToken).where(RefreshToken.user_id == user_id))
