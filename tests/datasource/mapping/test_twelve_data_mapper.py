from datetime import datetime, timezone

from src.datasource.mapping.twelve_data import (
    TwelveDataBarMapper,
)


def test_twelve_data_mapper_maps_payload_to_market_bars() -> None:
    mapper = TwelveDataBarMapper()

    payload = {
        "status": "ok",
        "values": [
            {
                "datetime": "2026-01-01 00:00:00",
                "open": "2625.10",
                "high": "2626.40",
                "low": "2624.80",
                "close": "2626.00",
            }
        ],
    }

    bars = mapper.map_bars(
        payload,
        symbol="XAUUSD",
        interval="1min",
    )

    assert len(bars) == 1

    bar = bars[0]

    assert bar.timestamp == datetime(
        2026,
        1,
        1,
        0,
        0,
        tzinfo=timezone.utc,
    )
    assert bar.open == 2625.10
    assert bar.high == 2626.40
    assert bar.low == 2624.80
    assert bar.close == 2626.00
    assert bar.volume is None
    assert bar.provider == "twelve_data"
    assert bar.symbol == "XAUUSD"
    assert bar.interval == "1min"
