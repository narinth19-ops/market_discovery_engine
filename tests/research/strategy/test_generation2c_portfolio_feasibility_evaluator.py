from datetime import datetime
from decimal import Decimal

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureTrade,
    build_exposure_minutes,
    aggregate_concurrent_exposure,
)


def test_exposure_minutes_use_inclusive_entry_exit_semantics():
    trade = ExposureTrade(
        strategy_id="STRAT_G1_0013_V1",
        entry_timestamp=datetime(2025, 1, 1, 10, 0),
        exit_timestamp=datetime(2025, 1, 1, 10, 2),
        position_multiplier=Decimal("5"),
    )

    minutes = build_exposure_minutes((trade,))

    assert len(minutes) == 3
    assert datetime(2025, 1, 1, 10, 0) in minutes
    assert datetime(2025, 1, 1, 10, 1) in minutes
    assert datetime(2025, 1, 1, 10, 2) in minutes


def test_same_strategy_overlapping_trades_remain_distinct():
    trades = (
        ExposureTrade(
            strategy_id="STRAT_G1_0013_V1",
            entry_timestamp=datetime(2025, 1, 1, 10, 0),
            exit_timestamp=datetime(2025, 1, 1, 10, 5),
            position_multiplier=Decimal("5"),
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0013_V1",
            entry_timestamp=datetime(2025, 1, 1, 10, 3),
            exit_timestamp=datetime(2025, 1, 1, 10, 6),
            position_multiplier=Decimal("7"),
        ),
    )

    result = aggregate_concurrent_exposure(trades)

    peak = result[datetime(2025, 1, 1, 10, 3)]

    assert peak.active_trade_count == 2
    assert peak.active_strategy_count == 1
    assert peak.summed_position_multiplier == Decimal("12")


def test_multiple_strategies_count_unique_strategies():
    trades = (
        ExposureTrade(
            strategy_id="STRAT_G1_0001_V1",
            entry_timestamp=datetime(2025, 1, 1, 10, 0),
            exit_timestamp=datetime(2025, 1, 1, 10, 5),
            position_multiplier=Decimal("3"),
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0013_V1",
            entry_timestamp=datetime(2025, 1, 1, 10, 0),
            exit_timestamp=datetime(2025, 1, 1, 10, 5),
            position_multiplier=Decimal("4"),
        ),
    )

    result = aggregate_concurrent_exposure(trades)

    peak = result[datetime(2025, 1, 1, 10, 0)]

    assert peak.active_trade_count == 2
    assert peak.active_strategy_count == 2
    assert peak.maximum_position_multiplier == Decimal("4")
