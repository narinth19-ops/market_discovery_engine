from typing import Any, Protocol


class HttpResponse(Protocol):
    def json(self) -> dict[str, Any]:
        ...


class HttpTransport(Protocol):
    def get(
        self,
        url: str,
        *,
        params: dict[str, object],
        timeout: float,
    ) -> HttpResponse:
        ...


class TwelveDataApiError(RuntimeError):
    def __init__(
        self,
        message: str,
        code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code


class TwelveDataClient:
    BASE_URL = "https://api.twelvedata.com/time_series"

    def __init__(
        self,
        api_key: str,
        transport: HttpTransport,
        timeout: float = 30.0,
    ) -> None:
        self._api_key = api_key
        self._transport = transport
        self._timeout = timeout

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
        response = self._transport.get(
            self.BASE_URL,
            params={
                "symbol": symbol,
                "interval": interval,
                "start_date": start_date,
                "end_date": end_date,
                "outputsize": output_size,
                "timezone": timezone,
                "format": "JSON",
                "apikey": self._api_key,
            },
            timeout=self._timeout,
        )

        payload = response.json()


        if payload.get("status") == "error":
            raise TwelveDataApiError(
                message=str(
                    payload.get(
                        "message",
                        "Twelve Data API request failed",
                    )
                ),
                code=payload.get("code"),
            )

        return payload
