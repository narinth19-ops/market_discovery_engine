from __future__ import annotations

from datetime import datetime, timedelta
import math

import pytest

from src.research.strategy.fixed_hypothesis_backtest import (
    CanonicalBar,
    FixedHypothesisBacktestEvaluator,
    FrozenEdgeOccurrence,
    FrozenStrategyHypothesis,
    TradeExitReason,
    TransactionCostConfig,
)


BASE = datetime(2024, 1, 2, 8, 0)
SOURCE_IDENTITY = "sha256:" + "a" * 64


def bar(
    offset: int,
    *,
    open_: float = 100.0,
    high: float = 100.5,
    low: float = 99.5,
    close: float = 100.0,
) -> CanonicalBar:
    return CanonicalBar(
        timestamp=BASE + timedelta(minutes=offset),
        open=open_,
        high=high,
        low=low,
        close=close,
    )


def event(offset: int, *, atr: float = 2.0) -> FrozenEdgeOccurrence:
    return FrozenEdgeOccurrence(
        strategy_hypothesis_id="STRAT_G1_TEST_V1",
        source_edge_id="EDGE_G1_TEST",
        source_candidate_identity=SOURCE_IDENTITY,
        timestamp=BASE + timedelta(minutes=offset),
        atr_at_condition=atr,
    )


def hypothesis() -> FrozenStrategyHypothesis:
    return FrozenStrategyHypothesis(
        strategy_hypothesis_id="STRAT_G1_TEST_V1",
        source_edge_id="EDGE_G1_TEST",
        source_candidate_identity=SOURCE_IDENTITY,
    )


def evaluate(
    bars: tuple[CanonicalBar, ...],
    events: tuple[FrozenEdgeOccurrence, ...] = (event(0),),
    costs: TransactionCostConfig | None = None,
):
    return FixedHypothesisBacktestEvaluator().evaluate(
        bars=bars,
        events=events,
        hypothesis=hypothesis(),
        costs=costs or TransactionCostConfig(),
    )


def timeout_bars() -> tuple[CanonicalBar, ...]:
    return (bar(0),) + tuple(bar(i) for i in range(1, 11))


def test_entry_uses_next_canonical_bar_open_not_signal_close() -> None:
    result = evaluate(
        (
            bar(0, close=101.0, high=101.5),
            bar(1, open_=103.0, high=103.5, low=102.5, close=103.0),
            *tuple(bar(i, open_=103.0, high=103.5, low=102.5, close=103.0) for i in range(2, 11)),
        )
    )
    trade = result.trades[0]
    assert trade.entry_timestamp == BASE + timedelta(minutes=1)
    assert trade.entry_price == 103.0
    assert trade.entry_price != 101.0


def test_short_take_profit_hit() -> None:
    result = evaluate((bar(0), bar(1, high=100.5, low=97.5, close=98.0)))
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.TAKE_PROFIT
    assert trade.take_profit == 98.0
    assert trade.exit_price == 98.0
    assert trade.gross_price_return == pytest.approx(0.02)


def test_short_stop_loss_hit() -> None:
    result = evaluate((bar(0), bar(1, high=102.5, low=99.5, close=102.0)))
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.STOP_LOSS
    assert trade.stop_loss == 102.0
    assert trade.exit_price == 102.0
    assert trade.gross_price_return == pytest.approx(-0.02)


def test_timeout_exits_at_tenth_entry_horizon_bar_close() -> None:
    result = evaluate(timeout_bars())
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.TIMEOUT
    assert trade.entry_timestamp == BASE + timedelta(minutes=1)
    assert trade.exit_timestamp == BASE + timedelta(minutes=10)
    assert trade.holding_bars == 10
    assert trade.exit_price == 100.0


def test_ninth_bar_is_not_timeout() -> None:
    bars = (bar(0),) + tuple(bar(i) for i in range(1, 10))
    result = evaluate(bars)
    assert result.trades == ()
    assert result.exclusions[-1].reason == "insufficient_exit_horizon"


def test_same_bar_tp_sl_collision_is_stop_first() -> None:
    result = evaluate((bar(0), bar(1, high=102.5, low=97.5)))
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.SAME_BAR_BOTH_HIT_STOP_FIRST
    assert trade.exit_price == 102.0


def test_gap_through_take_profit_fills_conservatively_at_barrier() -> None:
    result = evaluate(
        (
            bar(0),
            bar(1),
            bar(2, open_=97.0, high=97.5, low=96.5, close=97.0),
        )
    )
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.GAP_THROUGH_TAKE_PROFIT
    assert trade.exit_price == 98.0


def test_gap_through_stop_loss_fills_at_worse_open() -> None:
    result = evaluate(
        (
            bar(0),
            bar(1),
            bar(2, open_=103.0, high=103.5, low=102.5, close=103.0),
        )
    )
    trade = result.trades[0]
    assert trade.exit_reason is TradeExitReason.GAP_THROUGH_STOP_LOSS
    assert trade.exit_price == 103.0


def test_repeated_signal_while_pending_is_ignored() -> None:
    result = evaluate(timeout_bars(), (event(0), event(0)))
    assert len(result.trades) == 1
    assert any(x.reason == "signal_while_pending" for x in result.exclusions)


def test_repeated_signal_while_open_is_ignored() -> None:
    result = evaluate(timeout_bars(), (event(0), event(3)))
    assert len(result.trades) == 1
    assert any(x.reason == "signal_while_open" for x in result.exclusions)


def test_new_signal_after_exit_creates_new_trade() -> None:
    bars = (
        bar(0),
        bar(1, low=97.5),
        bar(2),
        bar(3, high=102.5),
    )
    result = evaluate(bars, (event(0), event(2)))
    assert len(result.trades) == 2
    assert [t.signal_timestamp for t in result.trades] == [
        BASE,
        BASE + timedelta(minutes=2),
    ]


def test_missing_immediate_next_bar_fails_closed() -> None:
    result = evaluate((bar(0), bar(2)), (event(0),))
    assert result.trades == ()
    assert result.exclusions[0].reason == "missing_next_canonical_bar"


@pytest.mark.parametrize("field", ["open", "high", "low", "close"])
@pytest.mark.parametrize("invalid", [math.nan, math.inf, -math.inf])
def test_non_finite_ohlc_is_rejected(field: str, invalid: float) -> None:
    values = {"open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0}
    values[field] = invalid
    with pytest.raises(ValueError, match="finite"):
        CanonicalBar(timestamp=BASE, **values)


@pytest.mark.parametrize("atr", [0.0, -1.0, math.nan, math.inf, -math.inf])
def test_invalid_atr_is_rejected(atr: float) -> None:
    with pytest.raises(ValueError, match="atr_at_condition"):
        event(0, atr=atr)


def test_replay_is_deterministic() -> None:
    bars = timeout_bars()
    first = evaluate(bars)
    second = evaluate(bars)
    assert first == second


def test_noncanonical_bar_order_is_rejected() -> None:
    with pytest.raises(ValueError, match="strictly increasing"):
        evaluate((bar(0), bar(2), bar(1)))


def test_noncanonical_event_order_is_rejected() -> None:
    with pytest.raises(ValueError, match="nondecreasing"):
        evaluate(timeout_bars(), (event(2), event(0)))


def test_costs_are_deducted_from_gross_return() -> None:
    costs = TransactionCostConfig(
        spread_return=0.001,
        commission_return=0.002,
        slippage_return=0.003,
        financing_return=0.004,
    )
    trade = evaluate(
        (bar(0), bar(1, low=97.5)),
        costs=costs,
    ).trades[0]
    assert trade.transaction_cost_return == pytest.approx(0.01)
    assert trade.net_return == pytest.approx(trade.gross_price_return - 0.01)


def test_zero_cost_net_equals_gross() -> None:
    trade = evaluate((bar(0), bar(1, low=97.5))).trades[0]
    assert trade.transaction_cost_return == 0.0
    assert trade.net_return == trade.gross_price_return


def test_trade_preserves_exact_lineage() -> None:
    trade = evaluate((bar(0), bar(1, low=97.5))).trades[0]
    assert trade.strategy_hypothesis_id == "STRAT_G1_TEST_V1"
    assert trade.source_edge_id == "EDGE_G1_TEST"
    assert trade.source_candidate_identity == SOURCE_IDENTITY
    assert trade.signal_timestamp == BASE
    assert trade.atr_at_signal == 2.0
    assert trade.trade_direction == -1
