from __future__ import annotations

from src.research.signal_filters.config_parser import (
    SignalFilterConfigParser,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


class SignalFilterBuilder:
    def __init__(
        self,
        registry: SignalFilterRegistry,
    ) -> None:
        self.registry = registry
        self.parser = SignalFilterConfigParser()

    def build(
        self,
        config: dict,
    ):
        filter_class = self.registry.resolve(
            config["name"]
        )

        params = config.get(
            "params",
            {},
        )

        if (
            "dimension" in params
            and "value" in params
        ):
            params = {
                "filter_value": (
                    self.parser.parse_filter_value(
                        params
                    )
                )
            }

        return filter_class(
            **params
        )
