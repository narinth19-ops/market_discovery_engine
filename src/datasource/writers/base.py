from typing import Protocol

from src.datasource.providers.market_bar import MarketBar


class HistoricalBarWriter(Protocol):
    def write_bars(
        self,
        bars: list[MarketBar],
    ) -> None:
        ...
