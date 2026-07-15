from collections.abc import Mapping
from datetime import datetime, timezone

from src.datasource.providers.market_bar import MarketBar


class TwelveDataBarMapper:
    def map_bars(
        self,
        payload: Mapping[str, object],
        *,
        symbol: str,
        interval: str,
    ) -> list[MarketBar]:
        values = payload.get("values", [])

        if not isinstance(values, list):
            raise TypeError("Twelve Data values must be a list")

        bars: list[MarketBar] = []

        for value in values:
            if not isinstance(value, Mapping):
                raise TypeError(
                    "Twelve Data bar value must be a mapping"
                )

            timestamp = datetime.strptime(
                str(value["datetime"]),
                "%Y-%m-%d %H:%M:%S",
            ).replace(tzinfo=timezone.utc)

            bars.append(
                MarketBar(
                    timestamp=timestamp,
                    open=float(value["open"]),
                    high=float(value["high"]),
                    low=float(value["low"]),
                    close=float(value["close"]),
                    volume=None,
                    provider="twelve_data",
                    symbol=symbol,
                    interval=interval,
                )
            )

        return bars
