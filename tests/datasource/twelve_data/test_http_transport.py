from src.datasource.twelve_data.http import (
    RequestsHttpTransport,
)


class SpyRequests:
    def __init__(self) -> None:
        self.call = None

    def get(
        self,
        url,
        *,
        params,
        timeout,
    ):
        self.call = {
            "url": url,
            "params": params,
            "timeout": timeout,
        }

        return "response"


def test_requests_http_transport_delegates_get() -> None:
    requests_client = SpyRequests()

    transport = RequestsHttpTransport(
        requests_client=requests_client,
    )

    response = transport.get(
        "https://api.twelvedata.com/time_series",
        params={
            "symbol": "XAU/USD",
        },
        timeout=30.0,
    )

    assert response == "response"

    assert requests_client.call == {
        "url": (
            "https://api.twelvedata.com/time_series"
        ),
        "params": {
            "symbol": "XAU/USD",
        },
        "timeout": 30.0,
    }
