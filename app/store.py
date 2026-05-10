from typing import Any

import httpx
from fastapi import HTTPException

from app.config import get_settings


class StoreClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.store_api_url.rstrip("/")
        self.timeout = settings.request_timeout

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
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.request(method, self.base_url + path, **kwargs)
        except httpx.HTTPError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        if response.status_code >= 400:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        return response.json() if response.content else None


store = StoreClient()
