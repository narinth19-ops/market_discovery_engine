from __future__ import annotations

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


def create_default_registry() -> SignalFilterRegistry:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    return registry
