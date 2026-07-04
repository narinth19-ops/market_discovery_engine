import pandas as pd

from src.research.candidate import (
    CandidateBuilder,
    CandidateDimensionRegistry,
    CandidateDiscoveryRunner,
    CandidateEvaluator,
    CandidateGenerator,
    CandidateRanker,
)


def test_runner_builds_evaluates_and_ranks_candidates():
    observations = pd.DataFrame(
        {
            "session": ["Asia", "Asia", "London", "London"],
            "weekday": ["Monday", "Monday", "Monday", "Monday"],
            "r_multiple": [1.0, 1.0, -1.0, 2.0],
        }
    )

    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia", "London"])
    registry.register("weekday", ["Monday"])

    runner = CandidateDiscoveryRunner(
        builder=CandidateBuilder(
            registry=registry,
            generator=CandidateGenerator(),
        ),
        evaluator=CandidateEvaluator(),
        ranker=CandidateRanker(),
    )

    ranked = runner.run(observations)

    assert [result.candidate.name for result in ranked] == [
        "session=Asia__weekday=Monday",
        "session=London__weekday=Monday",
    ]

    assert ranked[0].trades == 2
    assert ranked[0].profit_factor == float("inf")
    assert ranked[0].expectancy == 1.0


def test_runner_respects_min_trades():
    observations = pd.DataFrame(
        {
            "session": ["Asia", "London", "London"],
            "weekday": ["Monday", "Monday", "Monday"],
            "r_multiple": [5.0, 1.0, 1.0],
        }
    )

    registry = CandidateDimensionRegistry()
    registry.register("session", ["Asia", "London"])
    registry.register("weekday", ["Monday"])

    runner = CandidateDiscoveryRunner(
        builder=CandidateBuilder(
            registry=registry,
            generator=CandidateGenerator(),
        ),
        evaluator=CandidateEvaluator(),
        ranker=CandidateRanker(),
    )

    ranked = runner.run(observations, min_trades=2)

    assert [result.candidate.name for result in ranked] == [
        "session=London__weekday=Monday",
    ]
