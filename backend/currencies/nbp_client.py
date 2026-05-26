from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable

import requests
from django.conf import settings


# NBP API allows at most 93 days per range query for tables.
NBP_MAX_RANGE_DAYS = 93


class NBPClientError(Exception):
    pass


@dataclass
class NBPRate:
    code: str
    name: str
    rate: float
    effective_date: date
    table: str


class NBPClient:
    def __init__(self, base_url: str | None = None, table: str = "A", timeout: int = 10):
        self.base_url = (base_url or settings.NBP_API_BASE_URL).rstrip("/")
        self.table = table
        self.timeout = timeout

    def fetch_latest(self) -> list[NBPRate]:
        url = f"{self.base_url}/exchangerates/tables/{self.table}/?format=json"
        return self._request(url)

    def fetch_for_date(self, target: date) -> list[NBPRate]:
        url = (
            f"{self.base_url}/exchangerates/tables/{self.table}/"
            f"{target.isoformat()}/?format=json"
        )
        return self._request(url)

    def fetch_range(self, start: date, end: date) -> list[NBPRate]:
        if start > end:
            raise NBPClientError("start must be on or before end.")
        results: list[NBPRate] = []
        for chunk_start, chunk_end in self._chunk(start, end, NBP_MAX_RANGE_DAYS):
            url = (
                f"{self.base_url}/exchangerates/tables/{self.table}/"
                f"{chunk_start.isoformat()}/{chunk_end.isoformat()}/?format=json"
            )
            results.extend(self._request(url))
        return results

    @staticmethod
    def _chunk(start: date, end: date, size: int) -> Iterable[tuple[date, date]]:
        current = start
        while current <= end:
            chunk_end = min(current + timedelta(days=size - 1), end)
            yield current, chunk_end
            current = chunk_end + timedelta(days=1)

    def _request(self, url: str) -> list[NBPRate]:
        try:
            resp = requests.get(url, timeout=self.timeout)
        except requests.RequestException as exc:
            raise NBPClientError(f"Network error contacting NBP: {exc}") from exc

        if resp.status_code == 404:
            return []
        if resp.status_code >= 400:
            raise NBPClientError(
                f"NBP returned HTTP {resp.status_code} for {url}: {resp.text[:200]}"
            )

        try:
            payload = resp.json()
        except ValueError as exc:
            raise NBPClientError(f"NBP returned invalid JSON: {exc}") from exc

        return list(self._parse(payload))

    @staticmethod
    def _parse(payload) -> Iterable[NBPRate]:
        if not isinstance(payload, list):
            return
        for table in payload:
            table_no = table.get("table", "A")
            effective_date = date.fromisoformat(table["effectiveDate"])
            for entry in table.get("rates", []):
                yield NBPRate(
                    code=entry["code"],
                    name=entry["currency"],
                    rate=float(entry["mid"]),
                    effective_date=effective_date,
                    table=table_no,
                )
