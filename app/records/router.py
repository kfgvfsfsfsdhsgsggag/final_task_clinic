from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile

from app.dependencies.auth import require_admin
from app.schemas.common import Id, Pagination

from .service import RecordData, RecordOut, RecordService

router = APIRouter(prefix="/records", tags=["records"])
Service = Annotated[RecordService, Depends()]


@router.get("", response_model=list[RecordOut])
async def search(
    service: Service,
    page: Annotated[Pagination, Depends()],
    patient_id: Id | None = None,
    doctor_id: Id | None = None,
):
    return await service.search(page, patient_id, doctor_id)


@router.get("/{id}", response_model=RecordOut)
async def detail(id: Id, service: Service):
    return await service.get(id)


@router.post(
    "", response_model=RecordOut, status_code=201, dependencies=[Depends(require_admin)]
)
async def create(data: RecordData, service: Service):
    return await service.create(data)


@router.put("/{id}", response_model=RecordOut, dependencies=[Depends(require_admin)])
async def update(id: Id, data: RecordData, service: Service):
    return await service.update(id, data)


@router.delete("/{id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete(id: Id, service: Service):
    await service.delete(id)


@router.post("/{id}/pdf", response_model=RecordOut, dependencies=[Depends(require_admin)])
async def upload_pdf(id: Id, file: UploadFile, service: Service):
    return await service.upload(id, file)
