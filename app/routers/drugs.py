from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.adapters.drugs import Drug, OpenFDA
from app.schemas.common import Pagination

router = APIRouter(tags=["drugs"])


@router.get("/drugs", response_model=list[Drug])
async def search(
    name: Annotated[str, Query(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9 -]{1,79}$")],
    page: Annotated[Pagination, Depends()],
    reference: Annotated[OpenFDA, Depends()],
):
    return await reference.search(name, page.limit, page.offset)
