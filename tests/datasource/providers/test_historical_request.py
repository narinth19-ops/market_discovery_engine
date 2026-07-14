from datetime import datetime, timezone

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)


def test_historical_data_request_preserves_provider_neutral_parameters() -> None:
    start_time = datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )
    end_time = datetime(
        2026,
        2,
        1,
        tzinfo=timezone.utc,
    )

    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1min",
        start_time=start_time,
        end_time=end_time,
        chunk_size=5000,
    )

    assert request.symbol == "XAUUSD"
    assert request.interval == "1min"
    assert request.start_time == start_time
    assert request.end_time == end_time
    assert request.chunk_size == 5000
