import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request

from app.exceptions.handlers import error_response

logger = logging.getLogger("uvicorn.error")


async def log_request(request: Request, call_next):
    request.state.request_id = str(uuid4())
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error("request_id=%s exception=%s", request.state.request_id, type(exc).__name__)
        response = error_response(request, 500, "InternalError", "Internal server error")
    response.headers["X-Request-ID"] = request.state.request_id
    logger.info(
        "request_id=%s %s %s %s %.1fms",
        request.state.request_id,
        request.method,
        request.url.path,
        response.status_code,
        (perf_counter() - start) * 1000,
    )
    return response
