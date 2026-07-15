from collections.abc import Mapping
from datetime import datetime, timezone

from src.datasource.mapping.base import BarMapper
from src.datasource.providers.market_bar import MarketBar


class StubBarMapper:
    def map_bars(
        self,
        payload: Mapping[str, object],
        *,
        symbol: str,
        interval: str,
    ) -> list[MarketBar]:
        return [
            MarketBar(
                timestamp=datetime(
                    2026,
                    1,
                    1,
                    tzinfo=timezone.utc,
                ),
                open=2625.0,
                high=2626.0,
                low=2624.0,
                close=2625.5,
                volume=None,
                provider="stub",
                symbol=symbol,
                interval=interval,
            )
        ]


def test_bar_mapper_accepts_provider_specific_implementation() -> None:
    mapper: BarMapper = StubBarMapper()

    bars = mapper.map_bars(
        {
            "values": [],
        },
        symbol="XAUUSD",
        interval="1min",
    )

    assert len(bars) == 1
    assert bars[0].symbol == "XAUUSD"
    assert bars[0].interval == "1min"
    assert bars[0].provider == "stub"
