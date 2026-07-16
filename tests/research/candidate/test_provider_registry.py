from __future__ import annotations

import pytest

from src.research.candidate.dimension_provider import (
    CandidateDimensionProvider,
)
from src.research.candidate.provider_registry import (
    CandidateDimensionProviderRegistry,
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


class DuplicateSessionDimensionProvider(
    CandidateDimensionProvider
):
    def get_dimensions(self) -> dict[str, list[str]]:
        return {
            "session": ["NewYork"],
        }


def test_registers_provider_and_returns_dimensions() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(SessionDimensionProvider())

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
    }


def test_combines_dimensions_from_multiple_providers() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(SessionDimensionProvider())
    registry.register(WeekdayDimensionProvider())

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
        "weekday": ["Monday", "Tuesday"],
    }


def test_rejects_duplicate_provider_type() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(SessionDimensionProvider())

    with pytest.raises(
        ValueError,
        match="SessionDimensionProvider",
    ):
        registry.register(SessionDimensionProvider())


def test_rejects_duplicate_dimension_name() -> None:
    registry = CandidateDimensionProviderRegistry()

    registry.register(SessionDimensionProvider())

    with pytest.raises(
        ValueError,
        match="session",
    ):
        registry.register(
            DuplicateSessionDimensionProvider()
        )


def test_rejects_object_that_is_not_provider() -> None:
    registry = CandidateDimensionProviderRegistry()

    with pytest.raises(
        TypeError,
        match="CandidateDimensionProvider",
    ):
        registry.register(object())  # type: ignore[arg-type]


def test_returns_copy_of_dimension_values() -> None:
    registry = CandidateDimensionProviderRegistry()
    registry.register(SessionDimensionProvider())

    result = registry.get_dimensions()
    result["session"].append("NewYork")

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
    }
