from collections.abc import Mapping
from typing import Protocol

from src.datasource.providers.market_bar import MarketBar


class BarMapper(Protocol):
    def map_bars(
        self,
        payload: Mapping[str, object],
        *,
        symbol: str,
        interval: str,
    ) -> list[MarketBar]:
        ...
