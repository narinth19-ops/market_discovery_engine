import pytest

from src.research.candidate import (
    Candidate,
    CandidateGenerator,
    CandidateDimensionRegistry,
)


def test_generate_pairwise_candidates():
    generator = CandidateGenerator()

    candidates = generator.generate(
        {
            "session": ["Asia", "London"],
            "weekday": ["Monday", "Tuesday"],
        }
    )

    assert len(candidates) == 4
    assert Candidate(
        name="session=Asia__weekday=Monday",
        filters={"session": "Asia", "weekday": "Monday"},
    ) in candidates


def test_generate_single_dimension_when_enabled():
    generator = CandidateGenerator()

    candidates = generator.generate(
        {
            "session": ["Asia", "London"],
            "weekday": ["Monday"],
        },
        include_single_dimension=True,
        max_depth=1,
    )

    assert len(candidates) == 3
    assert Candidate(name="session=Asia", filters={"session": "Asia"}) in candidates
    assert Candidate(name="weekday=Monday", filters={"weekday": "Monday"}) in candidates


def test_generate_candidates_with_max_depth():
    generator = CandidateGenerator()

    candidates = generator.generate(
        {
            "session": ["Asia"],
            "weekday": ["Monday"],
            "atr_regime": ["high"],
        },
        max_depth=2,
    )

    names = {candidate.name for candidate in candidates}

    assert "session=Asia__weekday=Monday" in names
    assert "session=Asia__atr_regime=high" in names
    assert "weekday=Monday__atr_regime=high" in names
    assert "session=Asia__weekday=Monday__atr_regime=high" not in names


def test_registry_registers_dimensions():
    registry = CandidateDimensionRegistry()

    registry.register("session", ["Asia", "London"])
    registry.register("weekday", ["Monday"])

    assert registry.get_dimensions() == {
        "session": ["Asia", "London"],
        "weekday": ["Monday"],
    }


def test_registry_rejects_empty_name():
    registry = CandidateDimensionRegistry()

    with pytest.raises(ValueError):
        registry.register("", ["Asia"])


def test_registry_rejects_empty_values():
    registry = CandidateDimensionRegistry()

    with pytest.raises(ValueError):
        registry.register("session", [])
