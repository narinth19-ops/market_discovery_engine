from datetime import datetime, timezone

from src.datasource.providers.market_bar import (
    MarketBar,
)

from src.datasource.twelve_data.historical_adapter import (
    TwelveDataHistoricalAdapter,
)


class StubProvider:
    def iter_bars(self, request):
        yield [
            MarketBar(
                timestamp=datetime(
                    2026,
                    1,
                    1,
                    tzinfo=timezone.utc,
                ),
                open=4300.0,
                high=4310.0,
                low=4290.0,
                close=4305.0,
                volume=None,
                provider="stub",
                symbol=request.symbol,
                interval=request.interval,
            )
        ]


def test_adapter_returns_market_bar_objects():
    adapter = TwelveDataHistoricalAdapter(
        provider=StubProvider(),
    )

    result = list(
        adapter.load(
            symbol="XAUUSD",
            interval="1h",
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
        )
    )

    assert isinstance(
        result[0][0],
        MarketBar,
    )

    assert result[0][0].symbol == "XAUUSD"
