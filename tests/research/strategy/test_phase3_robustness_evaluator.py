from datetime import datetime, timedelta
from decimal import Decimal

from src.research.strategy.phase3_robustness_evaluator import (
    RobustnessEvidence,
    RobustnessTrade,
    classify_robustness,
    evaluate_cost_level,
    evaluate_path,
    evaluate_trade_concentration,
    pairwise_overlap,
)


BASE = datetime(2020, 1, 1)


def trade(offset: int, value: str, holding: int = 1) -> RobustnessTrade:
    entry = BASE + timedelta(minutes=offset)
    return RobustnessTrade(
        signal_timestamp=entry - timedelta(minutes=1),
        entry_timestamp=entry,
        exit_timestamp=entry + timedelta(minutes=holding - 1),
        gross_return=Decimal(value),
    )


def test_constant_round_trip_cost_is_subtracted_in_return_space() -> None:
    result = evaluate_cost_level(
        (trade(1, "0.0000100"), trade(2, "-0.0000020")),
        Decimal("0.0000025"),
    )
    assert result.net_returns == (Decimal("0.0000075"), Decimal("-0.0000045"))
    assert result.net_cumulative == Decimal("0.0000030")
    assert result.mean_net == Decimal("0.0000015")


def test_concentration_uses_ceiling_and_frozen_tie_break() -> None:
    trades = tuple(trade(i, "1") for i in range(99)) + (trade(99, "-50"),)
    result = evaluate_trade_concentration(trades)
    assert result.top_one_percent_count == 1
    assert result.top_five_percent_count == 5
    assert result.cumulative_excluding_top_one_percent == Decimal("48")


def test_path_reports_drawdown_duration_losing_streak_and_censoring() -> None:
    result = evaluate_path(tuple(trade(i, x) for i, x in enumerate(("2", "-1", "-1", "3", "-2"))))
    assert result.maximum_drawdown == Decimal("2")
    assert result.maximum_drawdown_duration == 2
    assert result.longest_losing_streak == 2
    assert result.final_drawdown_censored is True


def test_pairwise_overlap_uses_inclusive_exposure_minutes() -> None:
    left = (trade(1, "1", holding=3),)
    right = (trade(2, "1", holding=3),)
    result = pairwise_overlap(left, right)
    assert result.exposure_minute_jaccard == Decimal("0.5")
    assert result.exposure_intersection_over_smaller == Decimal(2) / Decimal(3)


def evidence(**overrides) -> RobustnessEvidence:
    values = dict(
        input_valid=True,
        trade_count=100,
        active_year_count=5,
        gross_cumulative_positive=True,
        gross_mean_positive=True,
        positive_at_any_positive_cost=True,
        fixed_segments_positive=True,
        second_half_positive=True,
        majority_active_years_positive=True,
        nonpositive_rolling_window_count=0,
        rolling_window_count=9,
        positive_after_top_one_percent_removal=True,
        independent_cost_reference_available=False,
        positive_at_independent_cost_reference=False,
    )
    values.update(overrides)
    return RobustnessEvidence(**values)


def test_classification_precedence_is_frozen() -> None:
    assert classify_robustness(evidence(input_valid=False)) == "R6"
    assert classify_robustness(evidence(positive_at_any_positive_cost=False)) == "R5"
    assert classify_robustness(evidence(fixed_segments_positive=False)) == "R3"
    assert classify_robustness(evidence(positive_after_top_one_percent_removal=False)) == "R4"
    assert classify_robustness(evidence()) == "R2"
    assert classify_robustness(evidence(independent_cost_reference_available=True, positive_at_independent_cost_reference=True)) == "R1"
