from fastapi import Depends
from pydantic import PastDate

from app.dependencies.auth import CurrentUser
from app.exceptions.errors import Forbidden, NotFound
from app.models import Patient
from app.schemas.common import Input, Name, Output, Pagination

from .repository import Patients


class PatientData(Input):
    name: Name
    birth_date: PastDate


class PatientOut(PatientData, Output):
    id: int
    user_id: int


class PatientService:
    def __init__(self, user: CurrentUser, repo: Patients = Depends()):
        self.repo = repo
        self.user = user

    async def scope(self, id: int | None) -> int | None:
        if self.user.role == "admin":
            return id
        own = await self.repo.own_id(self.user.id)
        if not own:
            raise NotFound("Create a patient profile first")
        if id is not None and own != id:
            raise Forbidden()
        return own

    async def get(self, id: int):
        await self.scope(id)
        patient = await self.repo.get(id)
        if not patient:
            raise NotFound("Patient not found")
        return patient

    async def search(self, page: Pagination, name: str | None):
        owner = None if self.user.role == "admin" else self.user.id
        return await self.repo.search(page, name, owner)

    async def create(self, data: PatientData):
        return await self.repo.save(Patient(user_id=self.user.id, **data.model_dump()))

    async def update(self, id: int, data: PatientData):
        patient = await self.get(id)
        patient.name, patient.birth_date = data.name, data.birth_date
        return await self.repo.save(patient)

    async def delete(self, id: int):
        await self.repo.remove(await self.get(id))
