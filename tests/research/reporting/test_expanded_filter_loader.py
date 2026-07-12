from __future__ import annotations

import pytest

from src.research.reporting.expanded_filter_loader import (
    deserialize_expanded_filter,
)


def test_deserialize_expanded_filter_converts_string_to_dict() -> None:
    value = (
        "{'session': 'asia', "
        "'weekday': 'Monday', "
        "'atr_regime': 'high_atr'}"
    )

    result = deserialize_expanded_filter(value)

    assert result == {
        "session": "asia",
        "weekday": "Monday",
        "atr_regime": "high_atr",
    }


def test_deserialize_expanded_filter_preserves_existing_dict() -> None:
    value = {
        "session": "london",
        "weekday": "Tuesday",
    }

    result = deserialize_expanded_filter(value)

    assert result is value


def test_deserialize_expanded_filter_rejects_non_dict_literal() -> None:
    with pytest.raises(
        ValueError,
        match="expanded_filter must deserialize to a dict",
    ):
        deserialize_expanded_filter(
            "['session=asia']"
        )
