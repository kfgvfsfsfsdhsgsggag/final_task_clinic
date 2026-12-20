from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from fastapi import Depends
from pydantic import AwareDatetime

from app.doctors.repository import Doctors
from app.exceptions.errors import AppError, Conflict, NotFound
from app.models import Appointment
from app.patients.service import PatientService
from app.schemas.common import Id, Input, Output, Pagination

from .repository import Appointments


class AppointmentData(Input):
    doctor_id: Id
    patient_id: Id
    starts_at: AwareDatetime


class AppointmentOut(AppointmentData, Output):
    id: int


class AppointmentService:
    def __init__(
        self,
        repo: Appointments = Depends(),
        patients: PatientService = Depends(),
        doctors: Doctors = Depends(),
    ):
        self.repo = repo
        self.patients = patients
        self.doctors = doctors

    async def search(self, page: Pagination, patient_id: int | None, doctor_id: int | None):
        return await self.repo.search(page, await self.patients.scope(patient_id), doctor_id)

    async def get(self, id: int, editing: bool = False):
        item = await self.repo.get(id, editing)
        if not item:
            raise NotFound("Appointment not found")
        await self.patients.scope(item.patient_id)
        if editing and item.starts_at <= datetime.now(UTC):
            raise Conflict("Appointment already started")
        return item

    async def check(self, data: AppointmentData, ignore: int | None = None):
        await self.patients.get(data.patient_id)
        doctor = await self.doctors.get(data.doctor_id, lock=True)
        if not doctor:
            raise NotFound("Doctor not found")
        if data.starts_at <= datetime.now(UTC):
            raise AppError("Choose a future slot")
        start = data.starts_at.astimezone(ZoneInfo("Europe/Moscow"))
        if start.minute not in (0, 30) or start.second or start.microsecond:
            raise AppError("Use a half-hour slot")
        if not doctor.start_hour <= start.hour < doctor.end_hour:
            raise AppError("Outside working hours")
        if await self.repo.busy(data.patient_id, data.doctor_id, start, ignore):
            raise Conflict("Time slot unavailable")

    async def create(self, data: AppointmentData):
        await self.check(data)
        return await self.repo.save(Appointment(**data.model_dump()))

    async def update(self, id: int, data: AppointmentData):
        item = await self.get(id, True)
        await self.check(data, id)
        item.patient_id, item.doctor_id, item.starts_at = (
            data.patient_id,
            data.doctor_id,
            data.starts_at,
        )
        return await self.repo.save(item)

    async def delete(self, id: int):
        await self.repo.remove(await self.get(id, True))
