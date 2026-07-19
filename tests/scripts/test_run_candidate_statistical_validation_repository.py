from __future__ import annotations


def test_build_observation_repository_uses_walk_forward_columns():
    from scripts import run_candidate_statistical_validation as runner
    from src.research.observations.schema import (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
    )

    repository = runner.build_observation_repository()

    assert (
        repository.columns
        is WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
    )
