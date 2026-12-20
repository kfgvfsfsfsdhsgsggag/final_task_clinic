from sqlalchemy import exists, func, select

from app.models import Appointment, Doctor
from app.repository import Repository
from app.schemas.common import Pagination


class Doctors(Repository[Doctor]):
    model = Doctor

    async def search(self, page: Pagination, specialty: str | None):
        query = select(Doctor).order_by(Doctor.id)
        if specialty:
            query = query.where(Doctor.specialty.icontains(specialty, autoescape=True))
        return await self.page(query, page)

    async def booked(self, id: int):
        return await self.db.scalar(
            select(
                exists().where(Appointment.doctor_id == id, Appointment.starts_at >= func.now())
            )
        )
