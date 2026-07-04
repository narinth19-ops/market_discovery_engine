from src.research.candidate import (
    Candidate,
    CandidateBuilder,
    CandidateDimensionRegistry,
    CandidateGenerator,
    DiscoveryCandidateSource,
    StaticCandidateSource,
)


def test_static_candidate_source_returns_candidates():
    candidates = [
        Candidate(name="session=Asia", filters={"session": "Asia"}),
        Candidate(name="session=London", filters={"session": "London"}),
    ]

    source = StaticCandidateSource(candidates=candidates)

    assert source.get_candidates() == candidates
    assert source.get_candidates() is not candidates


def test_discovery_candidate_source_builds_candidates():
    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia", "London"])
    registry.register("weekday", ["Monday"])

    source = DiscoveryCandidateSource(
        builder=CandidateBuilder(
            registry=registry,
            generator=CandidateGenerator(),
        )
    )

    candidates = source.get_candidates()

    assert candidates == [
        Candidate(
            name="session=Asia__weekday=Monday",
            filters={"session": "Asia", "weekday": "Monday"},
        ),
        Candidate(
            name="session=London__weekday=Monday",
            filters={"session": "London", "weekday": "Monday"},
        ),
    ]


def test_discovery_candidate_source_respects_generation_options():
    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia"])
    registry.register("weekday", ["Monday"])

    source = DiscoveryCandidateSource(
        builder=CandidateBuilder(
            registry=registry,
            generator=CandidateGenerator(),
        ),
        include_single_dimension=True,
        max_depth=1,
    )

    candidates = source.get_candidates()

    assert candidates == [
        Candidate(name="session=Asia", filters={"session": "Asia"}),
        Candidate(name="weekday=Monday", filters={"weekday": "Monday"}),
    ]
