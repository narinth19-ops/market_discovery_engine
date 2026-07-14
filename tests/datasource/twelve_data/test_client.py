from typing import Any

from src.datasource.twelve_data.client import TwelveDataClient


class StubResponse:
    def __init__(
        self,
        payload: dict[str, Any],
    ) -> None:
        self.payload = payload

    def json(self) -> dict[str, Any]:
        return self.payload


class SpyHttpTransport:
    def __init__(self) -> None:
        self.url: str | None = None
        self.params: dict[str, object] | None = None
        self.timeout: float | None = None

    def get(
        self,
        url: str,
        *,
        params: dict[str, object],
        timeout: float,
    ) -> StubResponse:
        self.url = url
        self.params = params
        self.timeout = timeout

        return StubResponse(
            {
                "status": "ok",
                "values": [],
            }
        )


def test_client_requests_time_series_and_returns_raw_payload() -> None:
    transport = SpyHttpTransport()
    client = TwelveDataClient(
        api_key="test-api-key",
        transport=transport,
        timeout=15.0,
    )

    payload = client.get_time_series(
        symbol="XAU/USD",
        interval="1min",
        start_date="2026-01-01 00:00:00",
        end_date="2026-01-02 00:00:00",
        output_size=5000,
        timezone="UTC",
    )

    assert transport.url == (
        "https://api.twelvedata.com/time_series"
    )
    assert transport.params == {
        "symbol": "XAU/USD",
        "interval": "1min",
        "start_date": "2026-01-01 00:00:00",
        "end_date": "2026-01-02 00:00:00",
        "outputsize": 5000,
        "timezone": "UTC",
        "format": "JSON",
        "apikey": "test-api-key",
    }
    assert transport.timeout == 15.0
    assert payload == {
        "status": "ok",
        "values": [],
    }


class ErrorResponse:
    def json(self) -> dict[str, Any]:
        return {
            "status": "error",
            "code": 429,
            "message": "API credits exhausted",
        }


class ErrorHttpTransport:
    def get(
        self,
        url: str,
        *,
        params: dict[str, object],
        timeout: float,
    ) -> ErrorResponse:
        return ErrorResponse()


def test_client_raises_twelve_data_api_error_for_error_payload() -> None:
    from src.datasource.twelve_data.client import TwelveDataApiError

    client = TwelveDataClient(
        api_key="test-api-key",
        transport=ErrorHttpTransport(),
    )

    try:
        client.get_time_series(
            symbol="XAU/USD",
            interval="1min",
            start_date="2026-01-01 00:00:00",
            end_date="2026-01-02 00:00:00",
            output_size=5000,
            timezone="UTC",
        )
    except TwelveDataApiError as error:
        assert error.code == 429
        assert str(error) == "API credits exhausted"
    else:
        raise AssertionError(
            "Expected TwelveDataApiError"
        )
