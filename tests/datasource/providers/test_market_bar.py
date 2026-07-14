from datetime import datetime, timezone

from src.datasource.providers.market_bar import MarketBar


def test_market_bar_preserves_canonical_ohlc_and_provenance() -> None:
    timestamp = datetime(
        2026,
        1,
        2,
        0,
        1,
        tzinfo=timezone.utc,
    )

    bar = MarketBar(
        timestamp=timestamp,
        open=2625.10,
        high=2626.40,
        low=2624.80,
        close=2626.00,
        volume=None,
        provider="twelve_data",
        symbol="XAUUSD",
        interval="1min",
    )

    assert bar.timestamp == timestamp
    assert bar.open == 2625.10
    assert bar.high == 2626.40
    assert bar.low == 2624.80
    assert bar.close == 2626.00
    assert bar.volume is None
    assert bar.provider == "twelve_data"
    assert bar.symbol == "XAUUSD"
    assert bar.interval == "1min"
