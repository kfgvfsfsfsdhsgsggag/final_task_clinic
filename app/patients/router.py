from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.common import Id, Pagination

from .service import PatientData, PatientOut, PatientService

router = APIRouter(prefix="/patients", tags=["patients"])
Service = Annotated[PatientService, Depends()]


@router.get("", response_model=list[PatientOut])
async def search(
    service: Service, page: Annotated[Pagination, Depends()], name: str | None = None
):
    return await service.search(page, name)


@router.get("/{id}", response_model=PatientOut)
async def detail(id: Id, service: Service):
    return await service.get(id)


@router.post("", response_model=PatientOut, status_code=201)
async def create(data: PatientData, service: Service):
    return await service.create(data)


@router.put("/{id}", response_model=PatientOut)
async def update(id: Id, data: PatientData, service: Service):
    return await service.update(id, data)


@router.delete("/{id}", status_code=204)
async def delete(id: Id, service: Service):
    await service.delete(id)
