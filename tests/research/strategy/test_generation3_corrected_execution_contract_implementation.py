from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from src.research.strategy.execution_contract import (
    fixed_generation1_execution_contract,
    fixed_generation3_execution_contract,
)
from src.research.strategy.fixed_hypothesis_backtest import (
    CanonicalBar,
    FixedHypothesisBacktestEvaluator,
    FrozenEdgeOccurrence,
    FrozenStrategyHypothesis,
    TransactionCostConfig,
)


CANDIDATE = "sha256:" + "a" * 64


def _hypothesis() -> FrozenStrategyHypothesis:
    return FrozenStrategyHypothesis(
        strategy_hypothesis_id="G3_DESIGN_02_V1",
        source_edge_id="EDGE_02",
        source_candidate_identity=CANDIDATE,
    )


def _event(timestamp: datetime, atr: float = 10.0) -> FrozenEdgeOccurrence:
    return FrozenEdgeOccurrence(
        strategy_hypothesis_id="G3_DESIGN_02_V1",
        source_edge_id="EDGE_02",
        source_candidate_identity=CANDIDATE,
        timestamp=timestamp,
        atr_at_condition=atr,
    )


def test_generation3_contract_is_distinct_from_generation1() -> None:
    g1 = fixed_generation1_execution_contract()
    g3 = fixed_generation3_execution_contract()

    assert g3.contract_identity != g1.contract_identity

    assert g1.take_profit_atr_multiple == 1.0
    assert g1.stop_loss_atr_multiple == 1.0

    assert g3.take_profit_atr_multiple == 1.25
    assert g3.stop_loss_atr_multiple == 0.90


def test_generation3_contract_exact_semantics() -> None:
    contract = fixed_generation3_execution_contract()

    assert contract.direction == -1

    assert (
        contract.entry_timing
        == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    )

    assert contract.atr_authority == "CONDITION_BAR_ATR14"
    assert contract.take_profit_atr_multiple == 1.25
    assert contract.stop_loss_atr_multiple == 0.90
    assert contract.timeout_bars == 10

    assert (
        contract.collision_policy
        == "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
    )

    assert (
        contract.return_convention
        == "SHORT_ENTRY_MINUS_EXIT_OVER_ENTRY"
    )

    assert (
        contract.cost_accounting
        == "NET_EQUALS_GROSS_MINUS_ADDITIVE_RETURN_COSTS"
    )


def test_generation3_evaluator_uses_explicit_contract_not_g1_default() -> None:
    contract = fixed_generation3_execution_contract()
    evaluator = FixedHypothesisBacktestEvaluator(contract=contract)

    assert evaluator.contract is contract
    assert evaluator.contract.take_profit_atr_multiple == 1.25
    assert evaluator.contract.stop_loss_atr_multiple == 0.90


def test_generation3_barriers_use_frozen_atr_multiples() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(
            timestamp=t0,
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
        ),
        CanonicalBar(
            timestamp=t0 + timedelta(minutes=1),
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
        ),
        CanonicalBar(
            timestamp=t0 + timedelta(minutes=2),
            open=100.0,
            high=101.0,
            low=99.0,
            close=100.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation3_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0, atr=10.0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert not result.trades

    # The trade remains open because neither barrier is touched.
    # Its final disposition is therefore an insufficient-horizon exclusion.
    assert len(result.exclusions) == 1
    assert result.exclusions[0].reason == "insufficient_exit_horizon"


def test_generation3_take_profit_is_entry_minus_1_25_atr() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(t0, 100.0, 101.0, 99.0, 100.0),
        CanonicalBar(
            t0 + timedelta(minutes=1),
            100.0,
            101.0,
            99.0,
            100.0,
        ),
        CanonicalBar(
            t0 + timedelta(minutes=2),
            100.0,
            101.0,
            87.0,
            90.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation3_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0, atr=10.0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert len(result.trades) == 1

    trade = result.trades[0]

    assert trade.entry_price == pytest.approx(100.0)
    assert trade.take_profit == pytest.approx(87.5)
    assert trade.stop_loss == pytest.approx(109.0)
    assert trade.exit_price == pytest.approx(87.5)


def test_generation3_stop_loss_is_entry_plus_0_90_atr() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(t0, 100.0, 101.0, 99.0, 100.0),
        CanonicalBar(
            t0 + timedelta(minutes=1),
            100.0,
            101.0,
            99.0,
            100.0,
        ),
        CanonicalBar(
            t0 + timedelta(minutes=2),
            100.0,
            110.0,
            99.0,
            109.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation3_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0, atr=10.0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert len(result.trades) == 1

    trade = result.trades[0]

    assert trade.entry_price == pytest.approx(100.0)
    assert trade.take_profit == pytest.approx(87.5)
    assert trade.stop_loss == pytest.approx(109.0)
    assert trade.exit_price == pytest.approx(109.0)


def test_generation3_same_bar_both_hit_is_excluded() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(t0, 100.0, 101.0, 99.0, 100.0),
        CanonicalBar(
            t0 + timedelta(minutes=1),
            100.0,
            101.0,
            99.0,
            100.0,
        ),
        CanonicalBar(
            t0 + timedelta(minutes=2),
            100.0,
            110.0,
            87.0,
            100.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation3_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0, atr=10.0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert result.trades == ()

    assert len(result.exclusions) == 1
    assert (
        result.exclusions[0].reason
        == "ambiguous_same_bar_barrier_ordering"
    )


def test_generation1_same_bar_behavior_is_unchanged() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(t0, 100.0, 101.0, 99.0, 100.0),
        CanonicalBar(
            t0 + timedelta(minutes=1),
            100.0,
            111.0,
            89.0,
            100.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation1_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0, atr=10.0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert len(result.trades) == 1

    assert (
        result.trades[0].exit_reason.value
        == "SAME_BAR_BOTH_HIT_STOP_FIRST"
    )


def test_generation3_missing_exact_t_plus_one_still_excludes() -> None:
    t0 = datetime(2025, 1, 1, 0, 0)

    bars = (
        CanonicalBar(t0, 100.0, 101.0, 99.0, 100.0),
        CanonicalBar(
            t0 + timedelta(minutes=2),
            100.0,
            101.0,
            99.0,
            100.0,
        ),
    )

    result = FixedHypothesisBacktestEvaluator(
        contract=fixed_generation3_execution_contract()
    ).evaluate(
        bars=bars,
        events=(_event(t0),),
        hypothesis=_hypothesis(),
        costs=TransactionCostConfig(),
    )

    assert result.trades == ()
    assert len(result.exclusions) == 1
    assert result.exclusions[0].reason == "missing_next_canonical_bar"


def test_generation3_factory_does_not_mutate_generation1_factory() -> None:
    before = fixed_generation1_execution_contract()
    _ = fixed_generation3_execution_contract()
    after = fixed_generation1_execution_contract()

    assert before == after

    assert before.take_profit_atr_multiple == 1.0
    assert before.stop_loss_atr_multiple == 1.0

    assert (
        before.collision_policy
        == "SAME_BAR_BOTH_HIT_STOP_LOSS_FIRST"
    )
