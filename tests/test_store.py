import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from fastapi import HTTPException

from app.store import StoreClient


class StoreClientTests(unittest.TestCase):
    def test_get_retries_429_with_retry_after(self):
        client = StoreClient()
        too_many = httpx.Response(
            429,
            text="Too Many Requests",
            headers={"Retry-After": "2", "X-RateLimit-Remaining": "0"},
            request=httpx.Request("GET", "https://store.test/items"),
        )
        ok = httpx.Response(
            200,
            json=[],
            request=httpx.Request("GET", "https://store.test/items"),
        )

        async def run():
            with patch.object(client, "_send", AsyncMock(side_effect=[too_many, ok])) as send:
                with patch("app.store.asyncio.sleep", AsyncMock()) as sleep:
                    result = await client.list({"record_type": "trello_task"})
                    return result, send.await_count, sleep.await_args.args[0]

        result, send_count, delay = asyncio.run(run())

        self.assertEqual(result, [])
        self.assertEqual(send_count, 2)
        self.assertEqual(delay, 2.0)

    def test_retry_delay_falls_back_when_retry_after_is_invalid(self):
        client = StoreClient()
        response = httpx.Response(
            429,
            headers={"Retry-After": "soon"},
            request=httpx.Request("GET", "https://store.test/items"),
        )

        self.assertEqual(client._retry_delay(response), 0.5)

    def test_upstream_error_uses_short_actionable_detail(self):
        client = StoreClient()
        html = "<html>" + ("Render upstream error " * 80) + "</html>"
        response = httpx.Response(
            502,
            text=html,
            headers={"content-type": "text/html"},
            request=httpx.Request("GET", "https://store.test/health"),
        )

        with self.assertRaises(HTTPException) as raised:
            client._parse(response, "GET", "/health")

        detail = raised.exception.detail
        self.assertEqual(detail["error"], "upstream_store_error")
        self.assertEqual(detail["status_code"], 502)
        self.assertEqual(detail["method"], "GET")
        self.assertEqual(detail["path"], "/health")
        self.assertEqual(detail["content_type"], "text/html")
        self.assertTrue(detail["body_truncated"])
        self.assertLessEqual(len(detail["body_preview"]), 500)
        self.assertNotIn("body", detail)

    def test_timeout_error_includes_path_and_timeout(self):
        client = StoreClient()

        async def run():
            with patch.object(client, "_pace", AsyncMock()):
                with patch("httpx.AsyncClient.request", AsyncMock(side_effect=httpx.ReadTimeout(""))):
                    await client._send("GET", "https://store.test/health", "/health")

        with self.assertRaises(HTTPException) as raised:
            asyncio.run(run())

        detail = raised.exception.detail
        self.assertEqual(detail["error"], "upstream_store_network_error")
        self.assertEqual(detail["error_type"], "ReadTimeout")
        self.assertEqual(detail["method"], "GET")
        self.assertEqual(detail["path"], "/health")
        self.assertEqual(detail["timeout_seconds"], client.timeout)


if __name__ == "__main__":
    unittest.main()
