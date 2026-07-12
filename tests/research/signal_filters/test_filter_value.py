from __future__ import annotations

import pytest

from src.research.signal_filters.filter_value import (
    FilterValue,
)


def test_filter_value_stores_dimension_and_value() -> None:
    value = FilterValue(
        dimension="atr_regime",
        value="high_atr",
    )

    assert value.dimension == "atr_regime"
    assert value.value == "high_atr"


def test_filter_value_rejects_empty_dimension() -> None:
    with pytest.raises(
        ValueError,
        match="dimension must not be empty",
    ):
        FilterValue(
            dimension="",
            value="high_atr",
        )


def test_filter_value_rejects_empty_value() -> None:
    with pytest.raises(
        ValueError,
        match="value must not be empty",
    ):
        FilterValue(
            dimension="atr_regime",
            value="",
        )
