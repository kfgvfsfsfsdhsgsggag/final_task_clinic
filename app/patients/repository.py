from sqlalchemy import select

from app.models import Patient
from app.repository import Repository
from app.schemas.common import Pagination


class Patients(Repository[Patient]):
    model = Patient

    async def search(self, page: Pagination, name: str | None, owner: int | None):
        query = select(Patient).order_by(Patient.id)
        if name:
            query = query.where(Patient.name.icontains(name, autoescape=True))
        if owner:
            query = query.where(Patient.user_id == owner)
        return await self.page(query, page)

    async def own_id(self, user_id: int):
        return await self.db.scalar(select(Patient.id).where(Patient.user_id == user_id))
