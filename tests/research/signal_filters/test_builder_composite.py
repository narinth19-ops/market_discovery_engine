from __future__ import annotations

from src.research.signal_filters.builder import (
    SignalFilterBuilder,
)
from src.research.signal_filters.builtin import (
    create_default_registry,
)
from src.research.signal_filters.composite_signal_filter import (
    CompositeSignalFilter,
)


def test_builder_creates_composite_from_filter_list() -> None:
    builder = SignalFilterBuilder(
        registry=create_default_registry(),
    )

    result = builder.build(
        [
            {
                "name": "atr_regime",
                "params": {
                    "dimension": "atr_regime",
                    "value": "high",
                },
            },
            {
                "name": "session",
                "params": {
                    "dimension": "session",
                    "value": "London",
                },
            },
        ]
    )

    assert isinstance(
        result,
        CompositeSignalFilter,
    )

    assert len(result.filters) == 2
