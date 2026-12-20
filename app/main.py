from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.adapters.s3 import storage_clients
from app.appointments import router as appointments
from app.core.config import settings
from app.core.database import engine
from app.doctors import router as doctors
from app.exceptions import handlers
from app.exceptions.errors import AppError
from app.middleware.logging import log_request
from app.patients import router as patients
from app.records import router as records
from app.routers import auth, drugs


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with httpx.AsyncClient(timeout=15) as client, storage_clients() as s3:
        app.state.http = client
        app.state.s3 = s3
        yield
    await engine.dispose()


app = FastAPI(title="Clinic API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Request-ID"],
)
app.middleware("http")(log_request)
app.add_exception_handler(AppError, handlers.app_error)
app.add_exception_handler(IntegrityError, handlers.integrity_error)
app.add_exception_handler(RequestValidationError, handlers.validation_error)
app.add_exception_handler(HTTPException, handlers.http_error)
for module in (auth, doctors, patients, appointments, records, drugs):
    app.include_router(module.router, prefix="/api")
