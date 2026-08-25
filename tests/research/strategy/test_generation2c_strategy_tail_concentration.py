from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureMinuteResult,
    Generation2CStrategyTailContribution,
    compute_generation2c_strategy_tail_concentration,
)


def _minute(
    *,
    active_trade_count: int,
    active_strategy_count: int,
    summed_multiplier: str,
    maximum_multiplier: str,
    strategy_ids: tuple[str, ...],
) -> ExposureMinuteResult:
    return ExposureMinuteResult(
        active_trade_count=active_trade_count,
        active_strategy_count=active_strategy_count,
        summed_position_multiplier=Decimal(summed_multiplier),
        maximum_position_multiplier=Decimal(maximum_multiplier),
        active_strategy_ids=strategy_ids,
    )


def _exposure() -> dict[datetime, ExposureMinuteResult]:
    return {
        datetime(2020, 1, 1, 0, 0): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_multiplier="1",
            maximum_multiplier="1",
            strategy_ids=("S01",),
        ),
        datetime(2020, 1, 1, 0, 1): _minute(
            active_trade_count=2,
            active_strategy_count=2,
            summed_multiplier="2",
            maximum_multiplier="1",
            strategy_ids=("S01", "S02"),
        ),
        datetime(2020, 1, 1, 0, 2): _minute(
            active_trade_count=2,
            active_strategy_count=2,
            summed_multiplier="3",
            maximum_multiplier="2",
            strategy_ids=("S02", "S03"),
        ),
        datetime(2020, 1, 1, 0, 3): _minute(
            active_trade_count=3,
            active_strategy_count=3,
            summed_multiplier="4",
            maximum_multiplier="2",
            strategy_ids=("S01", "S02", "S03"),
        ),
    }


def test_tail_concentration_uses_exact_canonical_quantiles() -> None:
    result = compute_generation2c_strategy_tail_concentration(
        _exposure(),
        strategy_ids=("S01", "S02", "S03"),
    )

    assert result.p95_threshold == Decimal("3.85")
    assert result.p99_threshold == Decimal("3.97")


def test_tail_membership_includes_threshold_equality() -> None:
    exposure = {
        datetime(2020, 1, 1, 0, 0): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_multiplier="1",
            maximum_multiplier="1",
            strategy_ids=("S01",),
        ),
        datetime(2020, 1, 1, 0, 1): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_multiplier="10",
            maximum_multiplier="10",
            strategy_ids=("S02",),
        ),
        datetime(2020, 1, 1, 0, 2): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_multiplier="10",
            maximum_multiplier="10",
            strategy_ids=("S03",),
        ),
    }

    result = compute_generation2c_strategy_tail_concentration(
        exposure,
        strategy_ids=("S01", "S02", "S03"),
    )

    assert result.p95_threshold == Decimal("10")
    assert result.p99_threshold == Decimal("10")
    assert result.p95_exposure_minute_count == 2
    assert result.p99_exposure_minute_count == 2


def test_tail_contribution_is_binary_per_strategy_per_minute() -> None:
    exposure = {
        datetime(2020, 1, 1, 0, 0): ExposureMinuteResult(
            active_trade_count=3,
            active_strategy_count=2,
            summed_position_multiplier=Decimal("10"),
            maximum_position_multiplier=Decimal("5"),
            active_strategy_ids=("S01", "S02"),
        ),
    }

    result = compute_generation2c_strategy_tail_concentration(
        exposure,
        strategy_ids=("S01", "S02", "S03"),
    )

    by_strategy = {
        item.strategy_id: item
        for item in result.strategy_contributions
    }

    assert by_strategy["S01"].p95_contribution_count == 1
    assert by_strategy["S01"].p99_contribution_count == 1
    assert by_strategy["S02"].p95_contribution_count == 1
    assert by_strategy["S02"].p99_contribution_count == 1


def test_tail_concentration_reports_zero_contribution_strategies() -> None:
    result = compute_generation2c_strategy_tail_concentration(
        _exposure(),
        strategy_ids=("S01", "S02", "S03", "S04"),
    )

    assert tuple(
        item.strategy_id
        for item in result.strategy_contributions
    ) == ("S01", "S02", "S03", "S04")

    zero = result.strategy_contributions[-1]

    assert zero == Generation2CStrategyTailContribution(
        strategy_id="S04",
        p95_contribution_count=0,
        p95_contribution_share=Decimal("0"),
        p99_contribution_count=0,
        p99_contribution_share=Decimal("0"),
    )


def test_tail_contribution_shares_use_tail_minute_denominator() -> None:
    exposure = {
        datetime(2020, 1, 1, 0, 0): _minute(
            active_trade_count=1,
            active_strategy_count=1,
            summed_multiplier="1",
            maximum_multiplier="1",
            strategy_ids=("S01",),
        ),
        datetime(2020, 1, 1, 0, 1): _minute(
            active_trade_count=2,
            active_strategy_count=2,
            summed_multiplier="10",
            maximum_multiplier="5",
            strategy_ids=("S01", "S02"),
        ),
        datetime(2020, 1, 1, 0, 2): _minute(
            active_trade_count=2,
            active_strategy_count=2,
            summed_multiplier="10",
            maximum_multiplier="5",
            strategy_ids=("S02", "S03"),
        ),
    }

    result = compute_generation2c_strategy_tail_concentration(
        exposure,
        strategy_ids=("S01", "S02", "S03"),
    )

    by_strategy = {
        item.strategy_id: item
        for item in result.strategy_contributions
    }

    assert result.p95_exposure_minute_count == 2
    assert result.p99_exposure_minute_count == 2

    assert by_strategy["S01"].p95_contribution_share == Decimal("0.5")
    assert by_strategy["S02"].p95_contribution_share == Decimal("1")
    assert by_strategy["S03"].p95_contribution_share == Decimal("0.5")

    assert (
        sum(
            item.p95_contribution_share
            for item in result.strategy_contributions
        )
        == Decimal("2")
    )


def test_tail_concentration_orders_strategy_identity_canonically() -> None:
    result = compute_generation2c_strategy_tail_concentration(
        _exposure(),
        strategy_ids=("S03", "S01", "S02"),
    )

    assert tuple(
        item.strategy_id
        for item in result.strategy_contributions
    ) == ("S01", "S02", "S03")


def test_tail_concentration_is_mapping_order_independent() -> None:
    first = _exposure()

    second = dict(reversed(tuple(first.items())))

    assert compute_generation2c_strategy_tail_concentration(
        first,
        strategy_ids=("S01", "S02", "S03"),
    ) == compute_generation2c_strategy_tail_concentration(
        second,
        strategy_ids=("S03", "S02", "S01"),
    )


def test_tail_concentration_rejects_empty_exposure() -> None:
    with pytest.raises(
        ValueError,
        match="family exposure must not be empty",
    ):
        compute_generation2c_strategy_tail_concentration(
            {},
            strategy_ids=("S01",),
        )
