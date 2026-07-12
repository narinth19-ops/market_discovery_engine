from __future__ import annotations

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.builder import (
    SignalFilterBuilder,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


def test_build_creates_filter_from_config() -> None:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    builder = SignalFilterBuilder(
        registry=registry,
    )

    signal_filter = builder.build(
        {
            "name": "atr_regime",
            "params": {
                "filter_value": FilterValue(
                    dimension="atr_regime",
                    value="high",
                ),
            },
        }
    )

    assert isinstance(
        signal_filter,
        ATRRegimeSignalFilter,
    )
