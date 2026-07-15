from __future__ import annotations

from typing import Any, Protocol

import requests


class RequestsLike(Protocol):
    def get(
        self,
        url: str,
        *,
        params: dict[str, object],
        timeout: float,
    ) -> Any:
        ...


class RequestsHttpTransport:
    def __init__(
        self,
        requests_client: RequestsLike | None = None,
    ) -> None:
        self._requests = (
            requests_client
            if requests_client is not None
            else requests
        )

    def get(
        self,
        url: str,
        *,
        params: dict[str, object],
        timeout: float,
    ) -> Any:
        return self._requests.get(
            url,
            params=params,
            timeout=timeout,
        )
