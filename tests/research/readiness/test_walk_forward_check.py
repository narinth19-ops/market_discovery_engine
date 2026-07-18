from __future__ import annotations

from src.research.readiness.walk_forward_check import (
    WalkForwardReadinessCheck,
)


class DummyWalkForward:
    pass


class DummyQuantileState:
    pass


def test_walk_forward_check_passes_with_valid_infrastructure() -> None:
    result = WalkForwardReadinessCheck().validate(
        available_columns={
            "timestamp",
            "outcome_value",
            "atr",
        },
        walk_forward_class=DummyWalkForward,
        quantile_state_class=DummyQuantileState,
    )

    assert result.passed is True


def test_walk_forward_check_reports_missing_columns() -> None:
    result = WalkForwardReadinessCheck().validate(
        available_columns={
            "timestamp",
            "atr",
        },
        walk_forward_class=DummyWalkForward,
        quantile_state_class=DummyQuantileState,
    )

    assert result.missing_columns == (
        "outcome_value",
    )

    assert result.passed is False


def test_walk_forward_check_reports_missing_walk_forward() -> None:
    result = WalkForwardReadinessCheck().validate(
        available_columns={
            "timestamp",
            "outcome_value",
            "atr",
        },
        walk_forward_class=None,
        quantile_state_class=DummyQuantileState,
    )

    assert result.walk_forward_available is False
    assert result.passed is False


def test_walk_forward_check_reports_missing_quantile_state() -> None:
    result = WalkForwardReadinessCheck().validate(
        available_columns={
            "timestamp",
            "outcome_value",
            "atr",
        },
        walk_forward_class=DummyWalkForward,
        quantile_state_class=None,
    )

    assert result.quantile_state_available is False
    assert result.passed is False
