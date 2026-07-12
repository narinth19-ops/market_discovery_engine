from __future__ import annotations

from src.research.signal_filters.base import SignalFilter
from src.research.signals.models import SignalObservation


class CompositeSignalFilter(SignalFilter):
    def __init__(
        self,
        filters: list[SignalFilter],
    ) -> None:
        if not filters:
            raise ValueError(
                "CompositeSignalFilter requires at least one filter"
            )

        self.filters = filters

    def matches(
        self,
        observation: SignalObservation,
    ) -> bool:
        return all(
            signal_filter.matches(
                observation
            )
            for signal_filter in self.filters
        )
