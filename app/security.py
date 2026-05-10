from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.config import get_settings


PUBLIC_PATHS = {"/health", "/ping", "/docs", "/openapi.json", "/redoc"}


class ApiKeyMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        key = get_settings().api_key
        if key and request.url.path not in PUBLIC_PATHS:
            if request.headers.get("x-api-key") != key:
                return JSONResponse({"detail": "Invalid API key"}, status_code=401)
        return await call_next(request)
