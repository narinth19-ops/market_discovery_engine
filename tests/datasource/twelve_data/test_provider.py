from datetime import datetime, timezone
from typing import Any

from src.datasource.providers.historical_request import (
    HistoricalDataRequest,
)
from src.datasource.twelve_data.provider import (
    TwelveDataProvider,
)


class SpyTwelveDataClient:
    def __init__(self) -> None:
        self.call: dict[str, object] | None = None

    def get_time_series(
        self,
        *,
        symbol: str,
        interval: str,
        start_date: str,
        end_date: str,
        output_size: int,
        timezone: str,
    ) -> dict[str, Any]:
        self.call = {
            "symbol": symbol,
            "interval": interval,
            "start_date": start_date,
            "end_date": end_date,
            "output_size": output_size,
            "timezone": timezone,
        }

        return {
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


class SpyBarMapper:
    def __init__(self) -> None:
        self.payload: dict[str, Any] | None = None
        self.symbol: str | None = None
        self.interval: str | None = None

    def map_bars(
        self,
        payload: dict[str, Any],
        *,
        symbol: str,
        interval: str,
    ) -> list[object]:
        self.payload = payload
        self.symbol = symbol
        self.interval = interval

        return ["mapped-bar"]


def test_provider_requests_and_maps_single_chunk() -> None:
    client = SpyTwelveDataClient()
    mapper = SpyBarMapper()
    provider = TwelveDataProvider(
        client=client,
        mapper=mapper,
    )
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

    chunks = list(provider.iter_bars(request))

    assert client.call == {
        "symbol": "XAU/USD",
        "interval": "1min",
        "start_date": "2026-01-01 00:00:00",
        "end_date": "2026-01-02 00:00:00",
        "output_size": 5000,
        "timezone": "UTC",
    }
    assert mapper.symbol == "XAUUSD"
    assert mapper.interval == "1min"
    assert chunks == [["mapped-bar"]]


def test_provider_normalizes_request_times_to_utc() -> None:
    client = SpyTwelveDataClient()
    mapper = SpyBarMapper()
    provider = TwelveDataProvider(
        client=client,
        mapper=mapper,
    )
    request = HistoricalDataRequest(
        symbol="XAUUSD",
        interval="1min",
        start_time=datetime.fromisoformat(
            "2026-01-01T07:00:00+07:00"
        ),
        end_time=datetime.fromisoformat(
            "2026-01-02T07:00:00+07:00"
        ),
        chunk_size=5000,
    )

    list(provider.iter_bars(request))

    assert client.call is not None
    assert client.call["start_date"] == (
        "2026-01-01 00:00:00"
    )
    assert client.call["end_date"] == (
        "2026-01-02 00:00:00"
    )
    assert client.call["timezone"] == "UTC"


class RecordingTwelveDataClient:
    def __init__(self) -> None:
        self.calls: list[dict[str, object]] = []

    def get_time_series(
        self,
        *,
        symbol: str,
        interval: str,
        start_date: str,
        end_date: str,
        output_size: int,
        timezone: str,
    ) -> dict[str, Any]:
        self.calls.append(
            {
                "symbol": symbol,
                "interval": interval,
                "start_date": start_date,
                "end_date": end_date,
                "output_size": output_size,
                "timezone": timezone,
            }
        )

        return {
            "status": "ok",
            "values": [
                {
                    "datetime": start_date,
                    "open": "2625.10",
                    "high": "2626.40",
                    "low": "2624.80",
                    "close": "2626.00",
                }
            ],
        }


class RecordingBarMapper:
    def __init__(self) -> None:
        self.payloads: list[dict[str, Any]] = []

    def map_bars(
        self,
        payload: dict[str, Any],
        *,
        symbol: str,
        interval: str,
    ) -> list[object]:
        self.payloads.append(payload)

        return [
            f"{symbol}:{interval}:{len(self.payloads)}"
        ]


def test_provider_streams_one_chunk_per_time_window() -> None:
    from datetime import timedelta

    client = RecordingTwelveDataClient()
    mapper = RecordingBarMapper()

    provider = TwelveDataProvider(
        client=client,
        mapper=mapper,
        window_size=timedelta(days=1),
    )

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
            3,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    chunks = list(
        provider.iter_bars(request)
    )

    assert [
        (
            call["start_date"],
            call["end_date"],
        )
        for call in client.calls
    ] == [
        (
            "2026-01-01 00:00:00",
            "2026-01-02 00:00:00",
        ),
        (
            "2026-01-02 00:00:00",
            "2026-01-03 00:00:00",
        ),
    ]

    assert chunks == [
        ["XAUUSD:1min:1"],
        ["XAUUSD:1min:2"],
    ]

class SpySleeper:
    def __init__(self) -> None:
        self.calls: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.calls.append(seconds)


def test_provider_sleeps_between_time_windows() -> None:
    from datetime import timedelta

    client = RecordingTwelveDataClient()
    mapper = RecordingBarMapper()
    sleeper = SpySleeper()

    provider = TwelveDataProvider(
        client=client,
        mapper=mapper,
        window_size=timedelta(days=1),
        request_delay=timedelta(seconds=2),
        sleeper=sleeper,
    )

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
            3,
            tzinfo=timezone.utc,
        ),
        chunk_size=5000,
    )

    list(provider.iter_bars(request))

    assert sleeper.calls == [2.0]
