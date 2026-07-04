from src.research.candidate import (
    Candidate,
    CandidateBuilder,
    CandidateDimensionRegistry,
    CandidateGenerator,
)


def test_builder_builds_candidates_from_registry():
    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia", "London"])
    registry.register("weekday", ["Monday"])

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
    )

    candidates = builder.build()

    assert len(candidates) == 2
    assert Candidate(
        name="session=Asia__weekday=Monday",
        filters={"session": "Asia", "weekday": "Monday"},
    ) in candidates


def test_builder_respects_max_depth():
    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia"])
    registry.register("weekday", ["Monday"])
    registry.register("atr_regime", ["high"])

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
    )

    candidates = builder.build(max_depth=2)

    names = {candidate.name for candidate in candidates}

    assert "session=Asia__weekday=Monday" in names
    assert "session=Asia__atr_regime=high" in names
    assert "weekday=Monday__atr_regime=high" in names
    assert "session=Asia__weekday=Monday__atr_regime=high" not in names


def test_builder_can_include_single_dimension_candidates():
    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia"])
    registry.register("weekday", ["Monday"])

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
    )

    candidates = builder.build(
        include_single_dimension=True,
        max_depth=1,
    )

    assert candidates == [
        Candidate(name="session=Asia", filters={"session": "Asia"}),
        Candidate(name="weekday=Monday", filters={"weekday": "Monday"}),
    ]
