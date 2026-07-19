from __future__ import annotations


def test_build_observation_repository_uses_walk_forward_columns():
    from scripts import run_candidate_statistical_validation as runner

    repository = runner.build_observation_repository()

    assert repository.columns == (
        "timestamp",
        "outcome_value",
        "outcome_metadata",
    )
