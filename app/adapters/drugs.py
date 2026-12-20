import httpx
from fastapi import Request
from pydantic import BaseModel

from app.exceptions.errors import AppError


class Drug(BaseModel):
    brand: str
    generic: str
    manufacturer: str


class DrugLookupError(AppError):
    status = 503
    message = "Drug reference unavailable"


class OpenFDA:
    def __init__(self, request: Request):
        self.http = request.app.state.http

    async def search(self, name: str, limit: int, offset: int) -> list[Drug]:
        params = {
            "search": f'openfda.generic_name:"{name}" OR openfda.brand_name:"{name}"',
            "limit": limit,
            "skip": offset,
        }
        try:
            response = await self.http.get("https://api.fda.gov/drug/label.json", params=params)
            if response.status_code == 404:
                return []
            response.raise_for_status()
            drugs = []
            for item in response.json()["results"]:
                fields = item["openfda"]
                drugs.append(
                    Drug(
                        brand=", ".join(fields.get("brand_name", [])),
                        generic=", ".join(fields.get("generic_name", [])),
                        manufacturer=", ".join(fields.get("manufacturer_name", [])),
                    )
                )
            return drugs
        except (httpx.HTTPError, ValueError, KeyError) as exc:
            raise DrugLookupError() from exc
