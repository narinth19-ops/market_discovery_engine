from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureTrade,
    Generation2CStrategyExposureSummary,
    summarize_generation2c_strategy_exposure,
)


def trade(
    strategy_id: str,
    entry_minute: int,
    exit_minute: int,
    multiplier: str,
) -> ExposureTrade:
    return ExposureTrade(
        strategy_id=strategy_id,
        entry_timestamp=datetime(
            2025,
            1,
            1,
            10,
            entry_minute,
        ),
        exit_timestamp=datetime(
            2025,
            1,
            1,
            10,
            exit_minute,
        ),
        position_multiplier=Decimal(multiplier),
    )


def test_strategy_summary_reports_required_frozen_metrics() -> None:
    strategy_id = "STRAT_G1_0013_V1"

    trades = (
        trade(strategy_id, 0, 2, "2"),
        trade(strategy_id, 1, 3, "4"),
    )

    result = summarize_generation2c_strategy_exposure(
        trades,
        family_exposure_minute_count=5,
    )

    assert isinstance(
        result,
        Generation2CStrategyExposureSummary,
    )

    assert result.strategy_hypothesis_id == strategy_id
    assert result.trade_count == 2

    # Union of inclusive exposure minutes:
    # 10:00, 10:01, 10:02, 10:03
    assert result.exposed_minute_count == 4
    assert result.family_exposure_minute_share == Decimal("0.8")

    # 10:01 and 10:02 contain both trades.
    assert result.maximum_concurrent_trade_count == 2
    assert (
        result.maximum_summed_position_multiplier
        == Decimal("6")
    )

    # Strategy-active multiplier by minute:
    # 10:00 = 2
    # 10:01 = 6
    # 10:02 = 6
    # 10:03 = 4
    assert (
        result.mean_active_position_multiplier
        == Decimal("4.5")
    )
    assert (
        result.median_active_position_multiplier
        == Decimal("5")
    )


def test_strategy_summary_preserves_same_strategy_overlapping_trades() -> None:
    strategy_id = "STRAT_G1_0022_V1"

    trades = (
        trade(strategy_id, 0, 4, "3"),
        trade(strategy_id, 2, 3, "5"),
        trade(strategy_id, 3, 3, "7"),
    )

    result = summarize_generation2c_strategy_exposure(
        trades,
        family_exposure_minute_count=5,
    )

    assert result.trade_count == 3
    assert result.exposed_minute_count == 5
    assert result.maximum_concurrent_trade_count == 3
    assert (
        result.maximum_summed_position_multiplier
        == Decimal("15")
    )


def test_strategy_summary_rejects_mixed_strategy_input() -> None:
    trades = (
        trade("STRAT_G1_0013_V1", 0, 1, "2"),
        trade("STRAT_G1_0022_V1", 0, 1, "3"),
    )

    with pytest.raises(
        ValueError,
        match="single Generation-2C strategy",
    ):
        summarize_generation2c_strategy_exposure(
            trades,
            family_exposure_minute_count=2,
        )


def test_strategy_summary_rejects_empty_trade_set() -> None:
    with pytest.raises(
        ValueError,
        match="strategy trades must not be empty",
    ):
        summarize_generation2c_strategy_exposure(
            (),
            family_exposure_minute_count=1,
        )


def test_strategy_summary_rejects_invalid_family_exposure_count() -> None:
    trades = (
        trade("STRAT_G1_0013_V1", 0, 0, "2"),
    )

    with pytest.raises(
        ValueError,
        match="family exposure minute count must be positive",
    ):
        summarize_generation2c_strategy_exposure(
            trades,
            family_exposure_minute_count=0,
        )


def test_strategy_summary_rejects_family_count_below_strategy_exposure() -> None:
    trades = (
        trade("STRAT_G1_0013_V1", 0, 2, "2"),
    )

    with pytest.raises(
        ValueError,
        match="family exposure minute count",
    ):
        summarize_generation2c_strategy_exposure(
            trades,
            family_exposure_minute_count=2,
        )


def test_strategy_summary_is_independent_of_trade_input_order() -> None:
    strategy_id = "STRAT_G1_0019_V1"

    first = (
        trade(strategy_id, 0, 2, "2"),
        trade(strategy_id, 1, 3, "4"),
        trade(strategy_id, 3, 4, "6"),
    )

    second = tuple(reversed(first))

    assert (
        summarize_generation2c_strategy_exposure(
            first,
            family_exposure_minute_count=5,
        )
        == summarize_generation2c_strategy_exposure(
            second,
            family_exposure_minute_count=5,
        )
    )
