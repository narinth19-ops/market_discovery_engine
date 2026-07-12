from __future__ import annotations

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.builtin import (
    create_default_registry,
)


def test_default_registry_contains_atr_regime_filter() -> None:
    registry = create_default_registry()

    assert (
        registry.resolve("atr_regime")
        is ATRRegimeSignalFilter
    )
