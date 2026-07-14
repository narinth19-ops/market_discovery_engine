from collections.abc import Iterator
from datetime import datetime, timezone

from src.datasource.providers.base import MarketDataProvider
from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.providers.market_bar import MarketBar


class StubMarketDataProvider:
    def iter_bars(
        self,
        request: HistoricalDataRequest,
    ) -> Iterator[list[MarketBar]]:
        yield [
            MarketBar(
                timestamp=request.start_time,
                open=2625.10,
                high=2626.40,
                low=2624.80,
                close=2626.00,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


def test_market_data_provider_accepts_streaming_implementation() -> None:
    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1min",
        start_time=datetime(
            2026,
            1,
            1,
            tzinfo=timezone.utc,
        ),
        end_time=datetime(
            2026,
            1,
            2,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    provider: MarketDataProvider = StubMarketDataProvider()

    chunks = provider.iter_bars(request)
    first_chunk = next(chunks)

    assert len(first_chunk) == 1
    assert first_chunk[0].symbol == "XAUUSD"
    assert first_chunk[0].provider == "stub"
