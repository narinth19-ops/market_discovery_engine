from __future__ import annotations

from src.research.candidate.defaults import (
    signal_filters_to_base_filters,
)


def test_signal_filters_convert_to_base_filters() -> None:
    result = signal_filters_to_base_filters(
        [
            {
                "name": "atr_regime",
                "params": {
                    "dimension": "atr_regime",
                    "value": "high",
                },
            }
        ]
    )

    assert result == {
        "atr_regime": "high",
    }
