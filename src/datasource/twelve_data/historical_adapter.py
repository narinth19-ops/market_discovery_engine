from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime


class TwelveDataHistoricalAdapter:
    def __init__(
        self,
        *,
        provider,
    ) -> None:
        self._provider = provider

    def iter_bars(
        self,
        request,
    ):
        yield from self._provider.iter_bars(
            request
        )

    def load(
        self,
        *,
        symbol: str,
        interval: str,
        start_time: datetime,
        end_time: datetime,
    ) -> Iterator[list[dict]]:
        from src.datasource.providers.historical_request import (
            HistoricalDataRequest,
        )

        request = HistoricalDataRequest(
            symbol=symbol,
            interval=interval,
            start_time=start_time,
            end_time=end_time,
            chunk_size=5000,
        )

        for bars in self._provider.iter_bars(
            request
        ):
            yield bars
