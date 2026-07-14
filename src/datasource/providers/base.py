from collections.abc import Iterator
from typing import Protocol

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.providers.market_bar import MarketBar


class MarketDataProvider(Protocol):
    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        ...
