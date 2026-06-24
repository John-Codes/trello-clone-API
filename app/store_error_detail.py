from typing import Any

import httpx


MAX_BODY_PREVIEW_CHARS = 500


def store_error_detail(
    response: httpx.Response,
    method: str,
    path: str,
) -> dict[str, Any]:
    body_preview = compact_body(response.text)
    return {
        "error": "upstream_store_error",
        "status_code": response.status_code,
        "method": method,
        "path": path,
        "content_type": response.headers.get("content-type", ""),
        "body_preview": body_preview,
        "body_truncated": len(body_preview) < len(response.text),
    }


def store_network_error_detail(
    exc: httpx.HTTPError,
    method: str,
    path: str,
    timeout: float,
) -> dict[str, Any]:
    return {
        "error": "upstream_store_network_error",
        "error_type": exc.__class__.__name__,
        "method": method,
        "path": path,
        "timeout_seconds": timeout,
        "message": str(exc) or exc.__class__.__name__,
    }


def compact_body(body: str) -> str:
    compacted = " ".join(body.split())
    return compacted[:MAX_BODY_PREVIEW_CHARS]
