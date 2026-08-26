from datetime import datetime, timedelta
from decimal import Decimal

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureTrade,
    ExposureMinuteResult,
    build_exposure_minutes,
    aggregate_concurrent_exposure,
)


def _aggregate_concurrent_exposure_oracle(
    trades: tuple[ExposureTrade, ...],
) -> dict[datetime, ExposureMinuteResult]:
    exposure: dict[datetime, ExposureMinuteResult] = {}

    for minute in sorted(build_exposure_minutes(trades)):
        active = tuple(
            trade
            for trade in trades
            if trade.entry_timestamp <= minute <= trade.exit_timestamp
        )
        strategy_ids = tuple(
            sorted({trade.strategy_id for trade in active})
        )
        multipliers = tuple(
            trade.position_multiplier for trade in active
        )
        exposure[minute] = ExposureMinuteResult(
            active_trade_count=len(active),
            active_strategy_count=len(strategy_ids),
            summed_position_multiplier=sum(
                multipliers,
                Decimal(0),
            ),
            maximum_position_multiplier=max(multipliers),
            active_strategy_ids=strategy_ids,
        )

    return exposure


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


def test_event_sweep_matches_frozen_minute_scan_semantics():
    start = datetime(2025, 1, 1, 10, 0)
    trades = (
        ExposureTrade(
            strategy_id="STRAT_G1_0001_V1",
            entry_timestamp=start,
            exit_timestamp=start + timedelta(minutes=2),
            position_multiplier=Decimal("3"),
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0013_V1",
            entry_timestamp=start + timedelta(minutes=2),
            exit_timestamp=start + timedelta(minutes=4),
            position_multiplier=Decimal("7"),
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0013_V1",
            entry_timestamp=start + timedelta(minutes=2),
            exit_timestamp=start + timedelta(minutes=2),
            position_multiplier=Decimal("5"),
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0001_V1",
            entry_timestamp=start + timedelta(minutes=7),
            exit_timestamp=start + timedelta(minutes=8),
            position_multiplier=Decimal("2"),
        ),
    )

    assert aggregate_concurrent_exposure(trades) == (
        _aggregate_concurrent_exposure_oracle(trades)
    )


def test_event_sweep_does_not_rescan_every_trade_for_every_minute():
    class CountingTrade:
        def __init__(self, trade: ExposureTrade) -> None:
            self.trade = trade
            self.timestamp_read_count = 0

        @property
        def strategy_id(self) -> str:
            return self.trade.strategy_id

        @property
        def position_multiplier(self) -> Decimal:
            return self.trade.position_multiplier

        @property
        def entry_timestamp(self) -> datetime:
            self.timestamp_read_count += 1
            return self.trade.entry_timestamp

        @property
        def exit_timestamp(self) -> datetime:
            self.timestamp_read_count += 1
            return self.trade.exit_timestamp

    start = datetime(2025, 1, 1, 10, 0)
    trades = tuple(
        CountingTrade(
            ExposureTrade(
                strategy_id="STRAT_G1_0013_V1",
                entry_timestamp=start,
                exit_timestamp=start + timedelta(minutes=99),
                position_multiplier=Decimal(index + 1),
            )
        )
        for index in range(100)
    )

    result = aggregate_concurrent_exposure(trades)  # type: ignore[arg-type]

    assert len(result) == 100
    assert sum(
        trade.timestamp_read_count for trade in trades
    ) == 200


def test_maximum_multiplier_preserves_exact_decimal_value():
    exact = Decimal(
        "1.123456789012345678901234567890123456789"
    )
    trade = ExposureTrade(
        strategy_id="STRAT_G1_0013_V1",
        entry_timestamp=datetime(2025, 1, 1, 10, 0),
        exit_timestamp=datetime(2025, 1, 1, 10, 0),
        position_multiplier=exact,
    )

    result = aggregate_concurrent_exposure((trade,))

    assert result[trade.entry_timestamp].maximum_position_multiplier == exact


def test_event_transition_preserves_canonical_decimal_sum_order():
    start = datetime(2025, 1, 1, 10, 0)
    earlier_multiplier = Decimal(
        "2.403916666666750718996527781"
    )
    later_multiplier = Decimal(
        "2.836045368619935409326010131"
    )
    trades = (
        ExposureTrade(
            strategy_id="STRAT_G1_0001_V1",
            entry_timestamp=start + timedelta(minutes=4),
            exit_timestamp=start + timedelta(minutes=6),
            position_multiplier=later_multiplier,
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0027_V1",
            entry_timestamp=start,
            exit_timestamp=start + timedelta(minutes=4),
            position_multiplier=earlier_multiplier,
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0023_V1",
            entry_timestamp=start,
            exit_timestamp=start + timedelta(minutes=4),
            position_multiplier=earlier_multiplier,
        ),
        ExposureTrade(
            strategy_id="STRAT_G1_0022_V1",
            entry_timestamp=start + timedelta(minutes=4),
            exit_timestamp=start + timedelta(minutes=6),
            position_multiplier=later_multiplier,
        ),
    )

    result = aggregate_concurrent_exposure(trades)

    assert result == _aggregate_concurrent_exposure_oracle(trades)
