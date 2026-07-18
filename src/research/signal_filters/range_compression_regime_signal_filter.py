from __future__ import annotations

from src.research.signal_filters.base import SignalFilter
from src.research.signal_filters.filter_value import FilterValue
from src.research.signals.models import SignalObservation


class RangeCompressionRegimeSignalFilter(SignalFilter):
    name = "range_compression_regime"

    def __init__(
        self,
        filter_value: FilterValue,
    ) -> None:
        if filter_value.dimension != self.name:
            raise ValueError(
                "FilterValue dimension must be "
                "'range_compression_regime'"
            )

        self.filter_value = filter_value

    def matches(
        self,
        observation: SignalObservation,
    ) -> bool:
        metadata = observation.event.metadata or {}

        return (
            metadata.get(self.name)
            == self.filter_value.value
        )
