from __future__ import annotations

import pytest

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
)
from src.research.candidate.provider_registry_bridge import (
    build_candidate_dimension_registry_from_providers,
)
from src.research.candidate.registry import (
    CandidateDimensionRegistry,
)


class SessionDimensionProvider(CandidateDimensionProvider):
    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "session": ["Asia", "London"],
        }


class WeekdayDimensionProvider(CandidateDimensionProvider):
    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "weekday": ["Monday", "Tuesday"],
        }


class EmptyValuesDimensionProvider(
    CandidateDimensionProvider
):
    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "session": [],
        }


def test_builds_empty_candidate_dimension_registry() -> None:
    provider_registry = CandidateDimensionProviderRegistry()

    registry = (
        build_candidate_dimension_registry_from_providers(
            provider_registry
        )
    )

    assert isinstance(
        registry,
        CandidateDimensionRegistry,
    )
    assert registry.get_dimensions() == {}


def test_builds_registry_from_one_provider() -> None:
    provider_registry = CandidateDimensionProviderRegistry()
    provider_registry.register(
        SessionDimensionProvider()
    )

    registry = (
        build_candidate_dimension_registry_from_providers(
            provider_registry
        )
    )

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
    }


def test_builds_registry_from_multiple_providers() -> None:
    provider_registry = CandidateDimensionProviderRegistry()
    provider_registry.register(
        SessionDimensionProvider()
    )
    provider_registry.register(
        WeekdayDimensionProvider()
    )

    registry = (
        build_candidate_dimension_registry_from_providers(
            provider_registry
        )
    )

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
        "weekday": ["Monday", "Tuesday"],
    }


def test_propagates_candidate_registry_validation() -> None:
    provider_registry = CandidateDimensionProviderRegistry()
    provider_registry.register(
        EmptyValuesDimensionProvider()
    )

    with pytest.raises(
        ValueError,
        match="values",
    ):
        build_candidate_dimension_registry_from_providers(
            provider_registry
        )
