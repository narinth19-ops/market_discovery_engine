from __future__ import annotations


def test_run_config_readiness_requires_implementation():
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    result = RunConfigReadinessCheck(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        max_depth=3,
        partial_forward_years={
            2026,
        },
    ).run()

    assert result.passed is True


def test_run_config_readiness_fails_without_dimensions():
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    result = RunConfigReadinessCheck(
        dimensions={},
        max_depth=3,
        partial_forward_years={
            2026,
        },
    ).run()

    assert result.passed is False


def test_run_config_readiness_fails_without_max_depth():
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    result = RunConfigReadinessCheck(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        max_depth=None,
        partial_forward_years={
            2026,
        },
    ).run()

    assert result.passed is False


def test_run_config_readiness_fails_without_partial_year_policy():
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    result = RunConfigReadinessCheck(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        max_depth=3,
        partial_forward_years=set(),
    ).run()

    assert result.passed is False


def test_run_config_check_uses_injected_configuration():
    from src.research.readiness.run_config_check import (
        RunConfigReadinessCheck,
    )

    result = RunConfigReadinessCheck(
        dimensions={
            "session": [
                "Asia",
            ],
        },
        max_depth=2,
        partial_forward_years={
            2026,
        },
    ).run()

    assert result.passed is True
