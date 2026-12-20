from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.auth import require_admin
from app.schemas.common import Id, Pagination

from .service import DoctorData, DoctorOut, DoctorService

router = APIRouter(prefix="/doctors", tags=["doctors"])
Service = Annotated[DoctorService, Depends()]


@router.get("", response_model=list[DoctorOut])
async def search(
    service: Service, page: Annotated[Pagination, Depends()], specialty: str | None = None
):
    return await service.search(page, specialty)


@router.get("/{id}", response_model=DoctorOut)
async def detail(id: Id, service: Service):
    return await service.get(id)


@router.post(
    "", response_model=DoctorOut, status_code=201, dependencies=[Depends(require_admin)]
)
async def create(data: DoctorData, service: Service):
    return await service.create(data)


@router.put("/{id}", response_model=DoctorOut, dependencies=[Depends(require_admin)])
async def update(id: Id, data: DoctorData, service: Service):
    return await service.update(id, data)


@router.delete("/{id}", status_code=204, dependencies=[Depends(require_admin)])
async def delete(id: Id, service: Service):
    await service.delete(id)
