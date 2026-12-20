from datetime import datetime

from sqlalchemy import exists, or_, select

from app.models import Appointment
from app.repository import Repository
from app.schemas.common import Pagination


class Appointments(Repository[Appointment]):
    model = Appointment

    async def search(self, page: Pagination, patient: int | None, doctor: int | None):
        query = select(Appointment).order_by(Appointment.starts_at, Appointment.id)
        if patient:
            query = query.where(Appointment.patient_id == patient)
        if doctor:
            query = query.where(Appointment.doctor_id == doctor)
        return await self.page(query, page)

    async def busy(self, patient: int, doctor: int, start: datetime, ignore: int | None):
        return await self.db.scalar(
            select(
                exists().where(
                    Appointment.starts_at == start,
                    Appointment.id != ignore,
                    or_(Appointment.patient_id == patient, Appointment.doctor_id == doctor),
                )
            )
        )
