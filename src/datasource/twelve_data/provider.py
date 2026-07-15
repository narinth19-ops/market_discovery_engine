from collections.abc import Iterator
from datetime import timezone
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
    ) -> None:
        self._client = client
        self._mapper = mapper

    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        start_time = request.start_time.astimezone(timezone.utc)
        end_time = request.end_time.astimezone(timezone.utc)

        payload = self._client.get_time_series(
            symbol=self._map_symbol(request.symbol),
            interval=request.interval,
            start_date=start_time.strftime(
                "%Y-%m-%d %H:%M:%S"
            ),
            end_date=end_time.strftime(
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

    @staticmethod
    def _map_symbol(symbol: str) -> str:
        if symbol == "XAUUSD":
            return "XAU/USD"

        return symbol
