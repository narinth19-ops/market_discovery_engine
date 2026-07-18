from __future__ import annotations


def test_default_runner_contains_candidate_registry_check():
    from src.research.readiness.default_runner import (
        run_discovery_readiness,
    )

    report = run_discovery_readiness()

    result_types = {
        type(check).__name__
        for check in report.checks
    }

    assert (
        "CandidateRegistryReadinessResult"
        in result_types
    )
