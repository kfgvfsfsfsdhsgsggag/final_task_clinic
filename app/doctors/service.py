from fastapi import Depends
from pydantic import Field, model_validator

from app.exceptions.errors import Conflict, NotFound
from app.models import Doctor
from app.schemas.common import Input, Name, Output, Pagination

from .repository import Doctors


class DoctorData(Input):
    name: Name
    specialty: Name
    start_hour: int = Field(9, ge=0, le=23)
    end_hour: int = Field(18, ge=1, le=24)

    @model_validator(mode="after")
    def check_hours(self):
        if self.start_hour >= self.end_hour:
            raise ValueError("Invalid working hours")
        return self


class DoctorOut(DoctorData, Output):
    id: int


class DoctorService:
    def __init__(self, repo: Doctors = Depends()):
        self.repo = repo

    async def get(self, id: int, lock: bool = False):
        doctor = await self.repo.get(id, lock)
        if not doctor:
            raise NotFound("Doctor not found")
        return doctor

    async def search(self, page: Pagination, specialty: str | None):
        return await self.repo.search(page, specialty)

    async def create(self, data: DoctorData):
        return await self.repo.save(Doctor(**data.model_dump()))

    async def update(self, id: int, data: DoctorData):
        doctor = await self.get(id, True)
        changed = (doctor.start_hour, doctor.end_hour) != (data.start_hour, data.end_hour)
        if changed and await self.repo.booked(id):
            raise Conflict("Doctor has future appointments")
        doctor.name, doctor.specialty = data.name, data.specialty
        doctor.start_hour, doctor.end_hour = data.start_hour, data.end_hour
        return await self.repo.save(doctor)

    async def delete(self, id: int):
        await self.repo.remove(await self.get(id, True))
