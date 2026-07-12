from __future__ import annotations

from src.research.signal_filters.filter_value import (
    FilterValue,
)


class SignalFilterConfigParser:
    def parse_filter_value(
        self,
        config: dict,
    ) -> FilterValue:
        return FilterValue(
            dimension=config["dimension"],
            value=config["value"],
        )
