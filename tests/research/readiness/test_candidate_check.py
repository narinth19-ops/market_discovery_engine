from __future__ import annotations

from src.research.candidate.builtin import (
    create_default_provider_registry,
)
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.dimension_provider import (
    StaticCandidateDimensionProvider,
)
from src.research.readiness.candidate_check import (
    CandidateRegistryReadinessCheck,
)


def test_candidate_registry_check_passes_for_default_registry() -> None:
    registry = create_default_provider_registry()

    result = CandidateRegistryReadinessCheck().validate(
        provider_registry=registry,
        required_dimensions=(
            "session",
            "weekday",
            "atr_regime",
            "breakout_strength_bucket",
        ),
    )

    assert result.passed is True


def test_candidate_registry_check_reports_missing_dimensions() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(
        StaticCandidateDimensionProvider(
            {
                "session": [
                    "Asia",
                ],
            }
        )
    )

    result = CandidateRegistryReadinessCheck().validate(
        provider_registry=registry,
        required_dimensions=(
            "session",
            "weekday",
        ),
    )

    assert result.missing_dimensions == (
        "weekday",
    )
    assert result.passed is False


def test_candidate_registry_check_reports_empty_dimensions() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(
        StaticCandidateDimensionProvider(
            {
                "session": [],
            }
        )
    )

    result = CandidateRegistryReadinessCheck().validate(
        provider_registry=registry,
        required_dimensions=(
            "session",
        ),
    )

    assert result.empty_dimensions == (
        "session",
    )
    assert result.passed is False
