"""Glue Home API client."""
from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from .const import API_BASE

_LOGGER = logging.getLogger(__name__)


class GlueApiError(Exception):
    """Generic API error."""


class GlueAuthError(GlueApiError):
    """Authentication error."""


class GlueApiClient:
    def __init__(self, api_key: str, session: aiohttp.ClientSession) -> None:
        self._api_key = api_key
        self._session = session
        self._headers = {
            "Authorization": f"Api-Key {api_key}",
            "Content-Type": "application/json",
        }

    async def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{API_BASE}{path}"
        try:
            async with self._session.request(
                method, url, headers=self._headers, **kwargs
            ) as resp:
                if resp.status == 401:
                    raise GlueAuthError("Invalid API key")
                if resp.status >= 400:
                    text = await resp.text()
                    raise GlueApiError(f"API error {resp.status}: {text}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise GlueApiError(f"Connection error: {err}") from err

    async def get_locks(self) -> list[dict]:
        return await self._request("GET", "/locks")

    async def get_lock(self, lock_id: str) -> dict:
        return await self._request("GET", f"/locks/{lock_id}")

    async def create_operation(self, lock_id: str, operation_type: str) -> dict:
        """operation_type: 'lock' or 'unlock'"""
        return await self._request(
            "POST",
            f"/locks/{lock_id}/operations",
            json={"type": operation_type},
        )

    async def get_operation(self, lock_id: str, op_id: str) -> dict:
        return await self._request("GET", f"/locks/{lock_id}/operations/{op_id}")

    async def wait_for_operation(
        self, lock_id: str, op_id: str, retries: int = 20, interval: float = 1.0
    ) -> dict:
        for _ in range(retries):
            op = await self.get_operation(lock_id, op_id)
            status = op.get("status", "")
            if status != "pending":
                return op
            await asyncio.sleep(interval)
        raise GlueApiError(f"Operation {op_id} timed out")
