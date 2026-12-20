from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User
from app.schemas.common import Pagination


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get(self, id: int, lock: bool = False) -> User | None:
        return await self.db.get(User, id, with_for_update=lock, populate_existing=lock)

    async def list_all(self, page: Pagination, name: str | None) -> list[User]:
        query = select(User)
        if name:
            query = query.where(User.name.icontains(name, autoescape=True))
        query = query.order_by(User.id).offset(page.offset).limit(page.limit)
        return list(await self.db.scalars(query))

    async def save(self, item: User) -> User:
        self.db.add(item)
        await self.db.flush()
        return item

    async def delete(self, item: User) -> None:
        await self.db.delete(item)
        await self.db.flush()

    async def by_email(self, email: str) -> User | None:
        return await self.db.scalar(select(User).where(User.email == email))

    async def lock_admins(self) -> list[int]:
        return list(
            await self.db.scalars(
                select(User.id).where(User.role == "admin").order_by(User.id).with_for_update()
            )
        )
