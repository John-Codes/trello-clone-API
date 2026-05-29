import asyncio
import unittest
from unittest.mock import AsyncMock, patch

import httpx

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


if __name__ == "__main__":
    unittest.main()
