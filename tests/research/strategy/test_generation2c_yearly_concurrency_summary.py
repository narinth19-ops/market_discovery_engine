from datetime import datetime
from decimal import Decimal

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureMinuteResult,
    summarize_generation2c_yearly_concurrency,
)


def minute(
    *,
    active_trades: int,
    active_strategies: int,
    summed_multiplier: str,
    maximum_multiplier: str,
) -> ExposureMinuteResult:
    return ExposureMinuteResult(
        active_trade_count=active_trades,
        active_strategy_count=active_strategies,
        summed_position_multiplier=Decimal(summed_multiplier),
        maximum_position_multiplier=Decimal(maximum_multiplier),
    )


def test_yearly_summary_partitions_by_calendar_year() -> None:
    exposure = {
        datetime(2024, 12, 31, 23, 59): minute(
            active_trades=1,
            active_strategies=1,
            summed_multiplier="2",
            maximum_multiplier="2",
        ),
        datetime(2025, 1, 1, 0, 0): minute(
            active_trades=2,
            active_strategies=2,
            summed_multiplier="5",
            maximum_multiplier="3",
        ),
    }

    result = summarize_generation2c_yearly_concurrency(exposure)

    assert tuple(result) == (2024, 2025)
    assert result[2024].exposure_minute_count == 1
    assert result[2025].exposure_minute_count == 1


def test_yearly_summary_reports_frozen_required_metrics() -> None:
    exposure = {
        datetime(2025, 1, 1, 10, 0): minute(
            active_trades=1,
            active_strategies=1,
            summed_multiplier="2",
            maximum_multiplier="2",
        ),
        datetime(2025, 1, 1, 10, 1): minute(
            active_trades=3,
            active_strategies=2,
            summed_multiplier="6",
            maximum_multiplier="4",
        ),
        datetime(2025, 1, 1, 10, 2): minute(
            active_trades=5,
            active_strategies=3,
            summed_multiplier="10",
            maximum_multiplier="5",
        ),
    }

    result = summarize_generation2c_yearly_concurrency(exposure)[2025]

    assert result.exposure_minute_count == 3

    assert result.mean_active_trade_count == Decimal("3")
    assert result.maximum_active_trade_count == 5

    assert result.mean_active_strategy_count == Decimal("2")
    assert result.maximum_active_strategy_count == 3

    assert result.mean_summed_position_multiplier == Decimal("6")
    assert result.p95_summed_position_multiplier == Decimal("9.6")
    assert result.p99_summed_position_multiplier == Decimal("9.92")
    assert result.maximum_summed_position_multiplier == Decimal("10")

    assert (
        result.maximum_simultaneous_full_atr_risk_fraction
        == Decimal("0.005")
    )


def test_yearly_summary_is_independent_of_input_mapping_order() -> None:
    first = {
        datetime(2025, 1, 1, 10, 0): minute(
            active_trades=1,
            active_strategies=1,
            summed_multiplier="2",
            maximum_multiplier="2",
        ),
        datetime(2025, 1, 1, 10, 1): minute(
            active_trades=2,
            active_strategies=2,
            summed_multiplier="5",
            maximum_multiplier="3",
        ),
    }

    second = dict(reversed(tuple(first.items())))

    assert (
        summarize_generation2c_yearly_concurrency(first)
        == summarize_generation2c_yearly_concurrency(second)
    )
