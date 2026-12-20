import asyncio
from datetime import date
from io import BytesIO

from fastapi import Depends, UploadFile
from pydantic import Field
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.adapters.s3 import S3Adapter
from app.dependencies.services import get_storage
from app.doctors.repository import Doctors
from app.exceptions.errors import AppError, NotFound
from app.models import MedicalRecord
from app.patients.service import PatientService
from app.schemas.common import Id, Input, Name, Output, Pagination

from .repository import Records


class RecordData(Input):
    patient_id: Id
    doctor_id: Id
    visit_date: date
    diagnosis: Name
    notes: str = Field(max_length=4000)


class RecordOut(RecordData, Output):
    id: int
    pdf_url: str | None = None


def validate_pdf(content: bytes):
    try:
        if not content.startswith(b"%PDF-") or not len(
            PdfReader(BytesIO(content), strict=True).pages
        ):
            raise AppError("Invalid PDF")
    except (PyPdfError, ValueError, TypeError, KeyError, IndexError) as exc:
        raise AppError("Invalid PDF") from exc


class RecordService:
    def __init__(
        self,
        repo: Records = Depends(),
        patients: PatientService = Depends(),
        doctors: Doctors = Depends(),
        storage: S3Adapter = Depends(get_storage),
    ):
        self.repo = repo
        self.patients = patients
        self.doctors = doctors
        self.storage = storage

    async def present(self, item: MedicalRecord):
        result = RecordOut.model_validate(item)
        if item.pdf_key:
            result.pdf_url = await self.storage.get_url(item.pdf_key)
        return result

    async def search(self, page: Pagination, patient_id: int | None, doctor_id: int | None):
        items = await self.repo.history(page, await self.patients.scope(patient_id), doctor_id)
        return [await self.present(item) for item in items]

    async def find(self, id: int, lock: bool = False):
        item = await self.repo.get(id, lock)
        if not item:
            raise NotFound("Record not found")
        await self.patients.scope(item.patient_id)
        return item

    async def get(self, id: int):
        return await self.present(await self.find(id))

    async def check(self, data: RecordData):
        if data.visit_date > date.today():
            raise AppError("Visit cannot be in the future")
        patient = await self.patients.get(data.patient_id)
        if data.visit_date < patient.birth_date:
            raise AppError("Visit predates birth")
        if not await self.doctors.get(data.doctor_id):
            raise NotFound("Doctor not found")

    async def create(self, data: RecordData):
        await self.check(data)
        return await self.present(await self.repo.save(MedicalRecord(**data.model_dump())))

    async def update(self, id: int, data: RecordData):
        item = await self.find(id, True)
        if item.patient_id != data.patient_id:
            raise AppError("Cannot transfer records")
        await self.check(data)
        item.doctor_id, item.diagnosis, item.visit_date, item.notes = (
            data.doctor_id,
            data.diagnosis,
            data.visit_date,
            data.notes,
        )
        return await self.present(await self.repo.save(item))

    async def upload(self, id: int, file: UploadFile):
        content = await file.read(5242881)
        if len(content) > 5242880:
            raise AppError("PDF exceeds 5 MiB")
        await asyncio.to_thread(validate_pdf, content)
        item = await self.find(id, True)
        self.storage.replaced_key = item.pdf_key
        item.pdf_key = await self.storage.upload(content)
        return await self.present(await self.repo.save(item))

    async def delete(self, id: int):
        item = await self.find(id, True)
        self.storage.replaced_key = item.pdf_key
        await self.repo.remove(item)
