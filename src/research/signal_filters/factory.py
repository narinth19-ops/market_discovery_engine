from __future__ import annotations

from src.research.signal_filters.base import SignalFilter
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


class SignalFilterFactory:
    def __init__(
        self,
        registry: SignalFilterRegistry,
    ) -> None:
        self.registry = registry

    def create(
        self,
        name: str,
        params: dict[str, object],
    ) -> SignalFilter:
        filter_type = self.registry.resolve(name)

        return filter_type(
            **params,
        )
