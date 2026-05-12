import logging
import time
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("trello_api")


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id") or uuid4().hex[:12]
        request.state.request_id = request_id
        start = time.perf_counter()
        client = request.client.host if request.client else "-"
        logger.info(
            "request.start id=%s method=%s path=%s query=%s client=%s",
            request_id, request.method, request.url.path, request.url.query or "-", client,
        )
        response = await call_next(request)
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        response.headers["x-request-id"] = request_id
        logger.info(
            "request.done id=%s status=%s duration_ms=%s",
            request_id, response.status_code, elapsed_ms,
        )
        return response
