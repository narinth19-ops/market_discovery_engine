from __future__ import annotations

from src.research.signal_filters.base import SignalFilter
from src.research.signal_filters.factory import (
    SignalFilterFactory,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


class SignalFilterBuilder:
    def __init__(
        self,
        registry: SignalFilterRegistry,
    ) -> None:
        self.factory = SignalFilterFactory(
            registry=registry,
        )

    def build(
        self,
        config: dict[str, object],
    ) -> SignalFilter:
        return self.factory.create(
            name=config["name"],
            params=config.get(
                "params",
                {},
            ),
        )
