from sqlalchemy import select

from app.models import MedicalRecord
from app.repository import Repository
from app.schemas.common import Pagination


class Records(Repository[MedicalRecord]):
    model = MedicalRecord

    async def history(self, page: Pagination, patient: int | None, doctor: int | None):
        query = select(MedicalRecord).order_by(
            MedicalRecord.visit_date.desc(), MedicalRecord.id.desc()
        )
        if patient:
            query = query.where(MedicalRecord.patient_id == patient)
        if doctor:
            query = query.where(MedicalRecord.doctor_id == doctor)
        return await self.page(query, page)
