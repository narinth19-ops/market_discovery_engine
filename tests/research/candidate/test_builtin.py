from __future__ import annotations

from src.research.candidate.builtin import (
    create_default_provider_registry,
)


def test_default_provider_registry_contains_all_builtin_dimensions() -> None:
    registry = create_default_provider_registry()

    assert registry.get_dimensions() == {
        "breakout_strength_bucket": [
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
        "atr_regime": [
            "low",
            "mid",
            "high",
        ],
        "range_compression_regime": [
            "compressed",
            "normal",
            "expanded",
        ],
        "parkinson_volatility_regime": [
            "low",
            "normal",
            "high",
        ],
        "session": [
            "Asia",
            "London",
            "NewYork",
        ],
        "weekday": [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
        ],
        "pdh_distance_bucket": [
            "below",
            "near",
            "above",
        ],
        "pdl_distance_bucket": [
            "below",
            "near",
            "above",
        ],
        "previous_day_high_rejection": [
            False,
            True,
        ],
        "previous_day_high_recovery_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
        "previous_day_low_rejection": [
            False,
            True,
        ],
        "previous_day_low_recovery_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
        "previous_day_high_sweep_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
        "previous_day_low_sweep_distance_bucket": [
            "none",
            "Q1",
            "Q2",
            "Q3",
            "Q4",
        ],
        "hour_of_day": list(range(24)),
        "hour_bucket": list(range(6)),
        "day_of_month": list(range(1, 32)),
        "week_of_month": list(range(1, 6)),
        "month": list(range(1, 13)),
    }
