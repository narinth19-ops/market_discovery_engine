from datetime import datetime, timezone

from src.models.candle import Candle


def test_candle_creation():
    candle = Candle(
        symbol="XAUUSD",
        timeframe="1h",
        timestamp=datetime(2024, 1, 1, 0, 0, tzinfo=timezone.utc),
        open=2000.0,
        high=2010.0,
        low=1995.0,
        close=2005.0,
        volume=0.0,
        source="histdata",
    )

    assert candle.symbol == "XAUUSD"
    assert candle.timeframe == "1h"
    assert candle.high >= candle.low
    assert candle.source == "histdata"
