"""Thin client for the REST API of Akkudoktor EOS (0.5.x)."""

from __future__ import annotations

import asyncio
from datetime import datetime

import aiohttp


class EosError(Exception):
    """EOS could not be reached or refused the request."""


class EosClient:
    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        self._session = session
        self._url = url.rstrip("/")

    async def _request(self, method: str, path: str, *, params=None, json=None, timeout: float = 20):
        try:
            async with self._session.request(method, self._url + path, params=params, json=json,
                                             timeout=aiohttp.ClientTimeout(total=timeout)) as response:
                if response.status >= 400:
                    detail = (await response.text())[:300]
                    raise EosError(f"{method} {path}: HTTP {response.status} {detail}")
                return await response.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as error:
            raise EosError(f"{method} {path}: {error}") from error

    async def health(self) -> dict:
        return await self._request("GET", "/v1/health", timeout=10)

    async def config(self) -> dict:
        return await self._request("GET", "/v1/config")

    async def plan(self) -> dict:
        return await self._request("GET", "/v1/energy-management/plan")

    async def solution(self) -> dict:
        return await self._request("GET", "/v1/energy-management/optimization/solution", timeout=30)

    async def forecast(self, keys, start: datetime, end: datetime) -> dict:
        """Prediction series on the 15 minute grid: {timestamp: {key: value}}."""
        params = [("keys", key) for key in keys] + [("start_datetime", start.isoformat()),
                                                    ("end_datetime", end.isoformat()), ("interval", "15 minutes")]
        result = await self._request("GET", "/v1/prediction/dataframe", params=params, timeout=30)
        return result.get("data") or {}

    async def put_config(self, path: str, value, secret: bool = False) -> None:
        """Set one value of the configuration. The answer of EOS (the whole configuration) is dropped."""
        try:
            await self._request("PUT", "/v1/config/" + path, json=value, timeout=60)
        except EosError:
            if secret:  # the answer of EOS to a refused value can repeat the value
                raise EosError(f"PUT {path}: refused") from None
            raise

    async def import_prediction(self, provider: str, data: dict) -> None:
        """Hand EOS a forecast series: start_datetime, interval and one list per key."""
        await self._request("PUT", "/v1/prediction/import/" + provider, json=data, timeout=30)

    async def save_config(self) -> None:
        await self._request("PUT", "/v1/config/file", timeout=30)

    async def put_measurement(self, key: str, value: float, when: datetime) -> None:
        await self._request("PUT", "/v1/measurement/value",
                            params={"datetime": when.isoformat(), "key": key, "value": str(value)})
