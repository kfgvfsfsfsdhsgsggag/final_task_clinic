from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.common import Pagination

Database = Annotated[AsyncSession, Depends(get_db, scope="function")]


class Repository[T]:
    model: type[T]

    def __init__(self, db: Database):
        self.db = db

    async def get(self, id: int, lock: bool = False) -> T | None:
        return await self.db.get(self.model, id, with_for_update=lock)

    async def page(self, query, page: Pagination) -> list[T]:
        return list(await self.db.scalars(query.offset(page.offset).limit(page.limit)))

    async def save(self, item: T) -> T:
        self.db.add(item)
        await self.db.flush()
        return item

    async def remove(self, item: T) -> None:
        await self.db.delete(item)
        await self.db.flush()
