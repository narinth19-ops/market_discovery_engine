from __future__ import annotations

from src.research.signal_filters.composite_signal_filter import (
    CompositeSignalFilter,
)
from src.research.signal_filters.config_parser import (
    SignalFilterConfigParser,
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
        config,
    ):
        if isinstance(config, list):
            return CompositeSignalFilter(
                [
                    self.build(item)
                    for item in config
                ]
            )

        name = config["name"]

        filter_class = self.registry.resolve(
            name
        )

        params = dict(
            config.get(
                "params",
                {},
            )
        )

        if name == "atr_regime":
            if "filter_value" not in params:
                params = {
                    "filter_value": (
                        self.parser.parse_filter_value(
                            params
                        )
                    )
                }

        elif name == "session":
            params = {
                "expected_session": params["value"]
            }

        elif name == "weekday":
            params = {
                "expected_weekday": params["value"]
            }

        return filter_class(
            **params
        )
