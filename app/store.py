import asyncio
from time import monotonic
from typing import Any

import httpx
from fastapi import HTTPException

from app.config import get_settings
from app.logging import logger


RETRY_STATUS = {429, 502, 503, 504}


class StoreClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.store_api_url.rstrip("/")
        self.timeout = settings.request_timeout
        self.interval = settings.store_request_interval
        self._lock = asyncio.Lock()
        self._last_request = 0.0

    async def health(self) -> dict[str, Any]:
        return await self._request("GET", "/health")

    async def create(self, data: dict[str, Any]) -> dict[str, Any]:
        return await self._request("POST", "/items", json=data)

    async def list(self, params: dict[str, Any]) -> list[dict[str, Any]]:
        data = await self._request("GET", "/items", params=params)
        return data if isinstance(data, list) else []

    async def get(self, item_id: str) -> dict[str, Any]:
        return await self._request("GET", f"/items/{item_id}")

    async def update(self, item_id: str, data: dict[str, Any]) -> dict[str, Any]:
        return await self._request("PUT", f"/items/{item_id}", json=data)

    async def delete(self, item_id: str) -> None:
        await self._request("DELETE", f"/items/{item_id}")

    async def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = self.base_url + path
        params = kwargs.get("params") or {}
        logger.info("store.request method=%s path=%s params=%s", method, path, params or "-")
        attempts = 2 if method == "GET" else 1
        for attempt in range(1, attempts + 1):
            response = await self._send(method, url, path, **kwargs)
            logger.info("store.response method=%s path=%s status=%s", method, path, response.status_code)
            if response.status_code not in RETRY_STATUS or attempt == attempts:
                return self._parse(response, method, path)
            logger.warning("store.retry method=%s path=%s status=%s", method, path, response.status_code)
            await asyncio.sleep(0.5)

    async def _send(self, method: str, url: str, path: str, **kwargs: Any) -> httpx.Response:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                await self._pace()
                return await client.request(method, url, **kwargs)
        except httpx.HTTPError as exc:
            logger.exception("store.network_error method=%s path=%s error=%s", method, path, exc)
            raise HTTPException(status_code=502, detail=str(exc)) from exc

    async def _pace(self) -> None:
        async with self._lock:
            wait = self.interval - (monotonic() - self._last_request)
            if wait > 0:
                await asyncio.sleep(wait)
            self._last_request = monotonic()

    def _parse(self, response: httpx.Response, method: str, path: str) -> Any:
        if response.status_code >= 400:
            logger.warning(
                "store.error method=%s path=%s status=%s body=%s",
                method, path, response.status_code, response.text[:500],
            )
            detail = {
                "error": "upstream_store_error",
                "status_code": response.status_code,
                "body": response.text,
            }
            raise HTTPException(status_code=response.status_code, detail=detail)
        return response.json() if response.content else None


store = StoreClient()
