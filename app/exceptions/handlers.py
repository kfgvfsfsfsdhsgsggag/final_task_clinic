from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.exceptions.errors import AppError, Conflict


def error_response(
    request: Request, status: int, code: str, message: str, details=None, headers=None
):
    error = {"code": code, "message": message}
    if details is not None:
        error["details"] = details
    return JSONResponse(
        {"error": error, "request_id": request.state.request_id},
        status_code=status,
        headers=headers,
    )


async def app_error(request: Request, exc: AppError):
    headers = {"WWW-Authenticate": "Bearer"} if exc.status == 401 else None
    return error_response(request, exc.status, type(exc).__name__, str(exc), headers=headers)


async def validation_error(request: Request, exc: RequestValidationError):
    fields = [
        {"field": ".".join(map(str, e["loc"])), "message": e["msg"]} for e in exc.errors()
    ]
    return error_response(request, 422, "ValidationError", "Invalid input", fields)


async def http_error(request: Request, exc: HTTPException):
    return error_response(
        request, exc.status_code, "HTTPError", str(exc.detail), headers=exc.headers
    )


async def integrity_error(request: Request, exc: IntegrityError):
    return await app_error(request, Conflict("Slot occupied or related data exists"))
