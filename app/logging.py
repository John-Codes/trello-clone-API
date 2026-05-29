import logging
import time
from contextvars import ContextVar
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("trello_api")
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")


def current_request_id() -> str:
    return request_id_var.get()


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("x-request-id") or uuid4().hex[:12]
        token = request_id_var.set(request_id)
        request.state.request_id = request_id
        start = time.perf_counter()
        client = request.client.host if request.client else "-"
        origin = request.headers.get("origin", "-")
        user_agent = request.headers.get("user-agent", "-")[:180]
        logger.info(
            "request.start id=%s method=%s path=%s query=%s client=%s origin=%s user_agent=%s",
            request_id,
            request.method,
            request.url.path,
            request.url.query or "-",
            client,
            origin,
            user_agent,
        )
        try:
            response = await call_next(request)
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            response.headers["x-request-id"] = request_id
            logger.info(
                "request.done id=%s method=%s path=%s status=%s duration_ms=%s",
                request_id,
                request.method,
                request.url.path,
                response.status_code,
                elapsed_ms,
            )
            return response
        except Exception:
            elapsed_ms = int((time.perf_counter() - start) * 1000)
            logger.exception(
                "request.error id=%s method=%s path=%s duration_ms=%s",
                request_id,
                request.method,
                request.url.path,
                elapsed_ms,
            )
            raise
        finally:
            request_id_var.reset(token)
