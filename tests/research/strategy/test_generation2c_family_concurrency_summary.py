from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureMinuteResult,
    Generation2CDistributionSummary,
    Generation2CFamilyConcurrencyResult,
    compute_generation2c_quantile,
    summarize_generation2c_family_concurrency,
)


def _minute(
    *,
    active_trade_count: int,
    active_strategy_count: int,
    summed_position_multiplier: str,
    maximum_position_multiplier: str,
) -> ExposureMinuteResult:
    return ExposureMinuteResult(
        active_trade_count=active_trade_count,
        active_strategy_count=active_strategy_count,
        summed_position_multiplier=Decimal(
            summed_position_multiplier
        ),
        maximum_position_multiplier=Decimal(
            maximum_position_multiplier
        ),
    )


def test_quantile_uses_frozen_linear_interpolation():
    values = (
        Decimal("0"),
        Decimal("10"),
        Decimal("20"),
        Decimal("30"),
        Decimal("40"),
    )

    assert compute_generation2c_quantile(
        values,
        Decimal("0.75"),
    ) == Decimal("30")

    assert compute_generation2c_quantile(
        values,
        Decimal("0.90"),
    ) == Decimal("36")


def test_quantile_reproduces_midpoint_median():
    values = (
        Decimal("1"),
        Decimal("2"),
        Decimal("3"),
        Decimal("4"),
    )

    assert compute_generation2c_quantile(
        values,
        Decimal("0.5"),
    ) == Decimal("2.5")


def test_quantile_rejects_empty_distribution():
    with pytest.raises(
        ValueError,
        match="quantile requires at least one value",
    ):
        compute_generation2c_quantile(
            (),
            Decimal("0.95"),
        )


def test_quantile_rejects_fraction_outside_unit_interval():
    with pytest.raises(
        ValueError,
        match="quantile fraction must be between 0 and 1",
    ):
        compute_generation2c_quantile(
            (Decimal("1"),),
            Decimal("1.01"),
        )


def test_family_summary_matches_frozen_distribution_contract():
    exposure = {
        datetime(2025, 1, 1, 10, 0): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_position_multiplier="2",
            maximum_position_multiplier="2",
        ),
        datetime(2025, 1, 1, 10, 1): _minute(
            active_trade_count=2,
            active_strategy_count=2,
            summed_position_multiplier="6",
            maximum_position_multiplier="4",
        ),
        datetime(2025, 1, 1, 10, 2): _minute(
            active_trade_count=3,
            active_strategy_count=3,
            summed_position_multiplier="12",
            maximum_position_multiplier="5",
        ),
        datetime(2025, 1, 1, 10, 3): _minute(
            active_trade_count=5,
            active_strategy_count=5,
            summed_position_multiplier="25",
            maximum_position_multiplier="8",
        ),
        datetime(2025, 1, 1, 10, 4): _minute(
            active_trade_count=9,
            active_strategy_count=9,
            summed_position_multiplier="35",
            maximum_position_multiplier="10",
        ),
    }

    result = summarize_generation2c_family_concurrency(
        exposure
    )

    assert isinstance(
        result,
        Generation2CFamilyConcurrencyResult,
    )

    assert result.exposure_minute_count == 5

    assert isinstance(
        result.active_trade_count,
        Generation2CDistributionSummary,
    )

    assert result.active_trade_count.minimum == Decimal("1")
    assert result.active_trade_count.median == Decimal("3")
    assert result.active_trade_count.mean == Decimal("4")
    assert result.active_trade_count.p75 == Decimal("5")
    assert result.active_trade_count.p90 == Decimal("7.4")
    assert result.active_trade_count.p95 == Decimal("8.2")
    assert result.active_trade_count.p99 == Decimal("8.84")
    assert result.active_trade_count.p999 == Decimal("8.984")
    assert result.active_trade_count.maximum == Decimal("9")

    assert (
        result.summed_position_multiplier.minimum
        == Decimal("2")
    )
    assert (
        result.summed_position_multiplier.maximum
        == Decimal("35")
    )

    assert (
        result.simultaneous_full_atr_risk_fraction.maximum
        == Decimal("0.009")
    )

    assert result.active_strategy_ge_2_count == 4
    assert result.active_strategy_ge_3_count == 3
    assert result.active_strategy_ge_5_count == 2
    assert result.active_strategy_eq_9_count == 1

    assert result.active_strategy_ge_2_share == Decimal("0.8")
    assert result.active_strategy_ge_3_share == Decimal("0.6")
    assert result.active_strategy_ge_5_share == Decimal("0.4")
    assert result.active_strategy_eq_9_share == Decimal("0.2")

    assert result.summed_multiplier_ge_5_count == 4
    assert result.summed_multiplier_ge_10_count == 3
    assert result.summed_multiplier_ge_20_count == 2
    assert result.summed_multiplier_ge_30_count == 1

    assert result.summed_multiplier_ge_5_share == Decimal("0.8")
    assert result.summed_multiplier_ge_10_share == Decimal("0.6")
    assert result.summed_multiplier_ge_20_share == Decimal("0.4")
    assert result.summed_multiplier_ge_30_share == Decimal("0.2")


def test_family_summary_is_independent_of_mapping_order():
    first = datetime(2025, 1, 1, 10, 0)
    second = datetime(2025, 1, 1, 10, 1)

    first_result = _minute(
        active_trade_count=1,
        active_strategy_count=1,
        summed_position_multiplier="2",
        maximum_position_multiplier="2",
    )
    second_result = _minute(
        active_trade_count=3,
        active_strategy_count=2,
        summed_position_multiplier="7",
        maximum_position_multiplier="4",
    )

    forward = {
        first: first_result,
        second: second_result,
    }
    reverse = {
        second: second_result,
        first: first_result,
    }

    assert summarize_generation2c_family_concurrency(
        forward
    ) == summarize_generation2c_family_concurrency(
        reverse
    )


def test_family_summary_rejects_empty_exposure_population():
    with pytest.raises(
        ValueError,
        match="family exposure must not be empty",
    ):
        summarize_generation2c_family_concurrency({})
