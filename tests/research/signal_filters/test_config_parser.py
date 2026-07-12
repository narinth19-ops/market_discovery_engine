from __future__ import annotations

from src.research.signal_filters.config_parser import (
    SignalFilterConfigParser,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)


def test_parse_filter_value_from_config() -> None:
    parser = SignalFilterConfigParser()

    result = parser.parse_filter_value(
        {
            "dimension": "atr_regime",
            "value": "high",
        }
    )

    assert result == FilterValue(
        dimension="atr_regime",
        value="high",
    )
