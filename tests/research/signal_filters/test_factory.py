from __future__ import annotations

import pytest

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.factory import (
    SignalFilterFactory,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)
from src.research.signal_filters.registry import (
    SignalFilterRegistry,
)


def test_create_filter_from_registry() -> None:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    factory = SignalFilterFactory(
        registry=registry,
    )

    signal_filter = factory.create(
        name="atr_regime",
        params={
            "filter_value": FilterValue(
                dimension="atr_regime",
                value="high",
            ),
        },
    )

    assert isinstance(
        signal_filter,
        ATRRegimeSignalFilter,
    )


def test_create_raises_for_unknown_filter() -> None:
    registry = SignalFilterRegistry()

    factory = SignalFilterFactory(
        registry=registry,
    )

    with pytest.raises(
        KeyError,
        match="unknown",
    ):
        factory.create(
            name="unknown",
            params={},
        )


def test_create_passes_parameters_to_filter() -> None:
    registry = SignalFilterRegistry()

    registry.register(
        "atr_regime",
        ATRRegimeSignalFilter,
    )

    factory = SignalFilterFactory(
        registry=registry,
    )

    filter_value = FilterValue(
        dimension="atr_regime",
        value="low",
    )

    signal_filter = factory.create(
        name="atr_regime",
        params={
            "filter_value": filter_value,
        },
    )

    assert (
        signal_filter.filter_value
        == filter_value
    )
