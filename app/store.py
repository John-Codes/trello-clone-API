import asyncio
from time import monotonic
from typing import Any

import httpx
from fastapi import HTTPException

from app.config import get_settings
from app.logging import current_request_id, logger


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
        request_id = current_request_id()
        logger.info(
            "store.request id=%s method=%s path=%s url=%s params=%s",
            request_id,
            method,
            path,
            self.base_url,
            params or "-",
        )
        attempts = 2 if method == "GET" else 1
        for attempt in range(1, attempts + 1):
            start = monotonic()
            response = await self._send(method, url, path, **kwargs)
            elapsed_ms = int((monotonic() - start) * 1000)
            logger.info(
                "store.response id=%s method=%s path=%s status=%s duration_ms=%s attempt=%s retry_after=%s rate_headers=%s",
                request_id,
                method,
                path,
                response.status_code,
                elapsed_ms,
                attempt,
                response.headers.get("retry-after", "-"),
                self._rate_limit_headers(response),
            )
            if response.status_code not in RETRY_STATUS or attempt == attempts:
                return self._parse(response, method, path)
            delay = self._retry_delay(response)
            logger.warning(
                "store.retry id=%s method=%s path=%s status=%s attempt=%s next_delay_s=%s body=%s",
                request_id,
                method,
                path,
                response.status_code,
                attempt,
                delay,
                response.text[:300],
            )
            await asyncio.sleep(delay)

    async def _send(self, method: str, url: str, path: str, **kwargs: Any) -> httpx.Response:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                await self._pace()
                return await client.request(method, url, **kwargs)
        except httpx.TimeoutException as exc:
            detail = self._network_detail(exc)
            logger.exception(
                "store.timeout id=%s method=%s path=%s timeout=%s error=%s",
                current_request_id(),
                method,
                path,
                self.timeout,
                detail,
            )
            raise HTTPException(status_code=502, detail=detail) from exc
        except httpx.ConnectError as exc:
            detail = self._network_detail(exc)
            logger.exception(
                "store.connection_error id=%s method=%s path=%s error=%s",
                current_request_id(),
                method,
                path,
                detail,
            )
            raise HTTPException(status_code=502, detail=detail) from exc
        except httpx.HTTPError as exc:
            detail = self._network_detail(exc)
            logger.exception(
                "store.network_error id=%s method=%s path=%s error=%s",
                current_request_id(),
                method,
                path,
                detail,
            )
            raise HTTPException(status_code=502, detail=detail) from exc

    async def _pace(self) -> None:
        async with self._lock:
            wait = self.interval - (monotonic() - self._last_request)
            if wait > 0:
                logger.info(
                    "store.pace id=%s wait_s=%.3f interval_s=%.3f",
                    current_request_id(),
                    wait,
                    self.interval,
                )
                await asyncio.sleep(wait)
            self._last_request = monotonic()

    def _parse(self, response: httpx.Response, method: str, path: str) -> Any:
        if response.status_code >= 400:
            logger.warning(
                "store.error id=%s method=%s path=%s status=%s retry_after=%s rate_headers=%s body=%s",
                current_request_id(),
                method,
                path,
                response.status_code,
                response.headers.get("retry-after", "-"),
                self._rate_limit_headers(response),
                response.text[:500],
            )
            detail = {
                "error": "upstream_store_error",
                "status_code": response.status_code,
                "body": response.text,
            }
            raise HTTPException(status_code=response.status_code, detail=detail)
        return response.json() if response.content else None

    def _retry_delay(self, response: httpx.Response) -> float:
        retry_after = response.headers.get("retry-after")
        if retry_after:
            try:
                return min(max(float(retry_after), 0.5), 10.0)
            except ValueError:
                logger.warning(
                    "store.retry_after_parse_failed id=%s value=%s",
                    current_request_id(),
                    retry_after,
                )
        return 0.5

    def _rate_limit_headers(self, response: httpx.Response) -> dict[str, str]:
        return {
            key: value
            for key, value in response.headers.items()
            if "rate" in key.lower() or key.lower() == "retry-after"
        }

    def _network_detail(self, exc: httpx.HTTPError) -> str:
        return str(exc) or exc.__class__.__name__


store = StoreClient()
