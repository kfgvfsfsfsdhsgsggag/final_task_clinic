from typing import Annotated

from fastapi import APIRouter, Depends

from app.schemas.common import Id, Pagination

from .service import AppointmentData, AppointmentOut, AppointmentService

router = APIRouter(prefix="/appointments", tags=["appointments"])
Service = Annotated[AppointmentService, Depends()]


@router.get("", response_model=list[AppointmentOut])
async def search(
    service: Service,
    page: Annotated[Pagination, Depends()],
    patient_id: Id | None = None,
    doctor_id: Id | None = None,
):
    return await service.search(page, patient_id, doctor_id)


@router.get("/{id}", response_model=AppointmentOut)
async def detail(id: Id, service: Service):
    return await service.get(id)


@router.post("", response_model=AppointmentOut, status_code=201)
async def create(data: AppointmentData, service: Service):
    return await service.create(data)


@router.put("/{id}", response_model=AppointmentOut)
async def update(id: Id, data: AppointmentData, service: Service):
    return await service.update(id, data)


@router.delete("/{id}", status_code=204)
async def delete(id: Id, service: Service):
    await service.delete(id)
