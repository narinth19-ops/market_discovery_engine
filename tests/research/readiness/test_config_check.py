from __future__ import annotations

from src.research.candidate.config import (
    CandidateDiscoveryConfig,
)
from src.research.readiness.config_check import (
    DiscoveryConfigReadinessCheck,
)


def test_config_check_passes_for_valid_config() -> None:
    config = CandidateDiscoveryConfig(
        dimensions={
            "session": [
                "Asia",
            ],
            "weekday": [
                "Monday",
            ],
        },
        signal_filters=[],
        max_depth=3,
    )

    result = DiscoveryConfigReadinessCheck().validate(
        config=config,
        available_dimensions={
            "session": [
                "Asia",
            ],
            "weekday": [
                "Monday",
            ],
        },
    )

    assert result.passed is True


def test_config_check_reports_missing_dimensions() -> None:
    config = CandidateDiscoveryConfig(
        dimensions={
            "unknown_dimension": [
                "value",
            ],
        },
        signal_filters=[],
    )

    result = DiscoveryConfigReadinessCheck().validate(
        config=config,
        available_dimensions={
            "session": [
                "Asia",
            ],
        },
    )

    assert result.missing_dimensions == (
        "unknown_dimension",
    )
    assert result.passed is False


def test_config_check_reports_invalid_signal_filter() -> None:
    config = CandidateDiscoveryConfig(
        dimensions={
            "atr_regime": [
                "low",
                "mid",
                "high",
            ],
        },
        signal_filters=[
            {
                "name": "atr_regime",
                "params": {
                    "dimension": "atr_regime",
                    "value": "extreme",
                },
            }
        ],
    )

    result = DiscoveryConfigReadinessCheck().validate(
        config=config,
        available_dimensions={
            "atr_regime": [
                "low",
                "mid",
                "high",
            ],
        },
    )

    assert result.invalid_filters == (
        "atr_regime",
    )
    assert result.passed is False


def test_config_check_reports_invalid_max_depth() -> None:
    config = CandidateDiscoveryConfig(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        signal_filters=[],
        max_depth=0,
    )

    result = DiscoveryConfigReadinessCheck().validate(
        config=config,
        available_dimensions={
            "session": [
                "Asia",
            ],
        },
    )

    assert result.invalid_max_depth is True
    assert result.passed is False
