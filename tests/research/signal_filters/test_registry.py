from __future__ import annotations

import pytest

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


def test_register_and_resolve_filter() -> None:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    assert (
        registry.resolve("atr_regime")
        is ATRRegimeSignalFilter
    )


def test_raises_when_filter_not_registered() -> None:
    registry = SignalFilterRegistry()

    with pytest.raises(
        KeyError,
        match="unknown",
    ):
        registry.resolve("unknown")


def test_raises_when_registering_duplicate_name() -> None:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    with pytest.raises(
        ValueError,
        match="atr_regime",
    ):
        registry.register(
            "atr_regime",
            ATRRegimeSignalFilter,
        )
