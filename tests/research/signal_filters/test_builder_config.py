from __future__ import annotations

from src.research.signal_filters.builder import (
    SignalFilterBuilder,
)
from src.research.signal_filters.builtin import (
    create_default_registry,
)
from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)


def test_builder_accepts_raw_config_dict() -> None:
    builder = SignalFilterBuilder(
        registry=create_default_registry(),
    )

    result = builder.build(
        {
            "name": "atr_regime",
            "params": {
                "dimension": "atr_regime",
                "value": "high",
            },
        }
    )

    assert isinstance(
        result,
        ATRRegimeSignalFilter,
    )
