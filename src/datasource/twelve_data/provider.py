from collections.abc import Callable, Iterator
from datetime import timedelta, timezone
from time import sleep
from typing import Any, Protocol

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.providers.market_bar import MarketBar


class TwelveDataClientLike(Protocol):
    def get_time_series(
        self,
        *,
        symbol: str,
        interval: str,
        start_date: str,
        end_date: str,
        output_size: int,
        timezone: str,
    ) -> dict[str, Any]:
        ...


class BarMapperLike(Protocol):
    def map_bars(
        self,
        payload: dict[str, Any],
        *,
        symbol: str,
        interval: str,
    ) -> list[MarketBar]:
        ...


class TwelveDataProvider:
    def __init__(
        self,
        client: TwelveDataClientLike,
        mapper: BarMapperLike,
        window_size: timedelta | None = None,
        request_delay: timedelta | None = None,
        sleeper: Callable[[float], None] = sleep,
    ) -> None:
        self._client = client
        self._mapper = mapper
        self._window_size = window_size
        self._request_delay = request_delay
        self._sleeper = sleeper

    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        start_time = request.start_time.astimezone(timezone.utc)
        end_time = request.end_time.astimezone(timezone.utc)

        window_start = start_time
        is_first_window = True

        while window_start < end_time:
            if (
                not is_first_window
                and self._request_delay is not None
            ):
                self._sleeper(
                    self._request_delay.total_seconds()
                )

            window_end = end_time

            if self._window_size is not None:
                window_end = min(
                    window_start + self._window_size,
                    end_time,
                )

            payload = self._client.get_time_series(
                symbol=self._map_symbol(request.symbol),
                interval=request.interval,
                start_date=window_start.strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                end_date=(
                    window_end - timedelta(seconds=1)
                ).strftime(
                    "%Y-%m-%d %H:%M:%S"
                ),
                output_size=request.chunk_size,
                timezone="UTC",
            )

            yield self._mapper.map_bars(
                payload,
                symbol=request.symbol,
                interval=request.interval,
            )

            if self._window_size is None:
                break

            window_start = window_end
            is_first_window = False

    @staticmethod
    def _map_symbol(symbol: str) -> str:
        if symbol == "XAUUSD":
            return "XAU/USD"

        return symbol
