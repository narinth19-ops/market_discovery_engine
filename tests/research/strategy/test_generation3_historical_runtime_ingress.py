from __future__ import annotations

from datetime import datetime, timedelta
import math

import pytest

from src.research.strategy.generation3_historical_runtime_ingress import (
    build_canonical_bars,
    build_result_payload,
    generation3_cost_scenarios,
    generation3_hypotheses,
    materialize_occurrences,
)
from src.research.strategy.generation3_historical_evaluation_runner import (
    generation3_historical_backtest_evaluator,
    generation3_historical_execution_contract,
)


T0 = datetime(2020, 1, 2, 10, 0)


def _rows(count: int, *, low: float = 99.5, high: float = 100.5, close: float = 100.0):
    return tuple(
        {"timestamp": T0 + timedelta(minutes=i), "open": 100.0, "high": high, "low": low, "close": close}
        for i in range(count)
    )


def test_exact_family_occurrences_and_condition_atr_are_bound() -> None:
    hypotheses = generation3_hypotheses()
    assert tuple(x.strategy_hypothesis_id for x in hypotheses) == (
        "G3_DESIGN_02_V1", "G3_DESIGN_04_V1", "G3_DESIGN_07_V1",
        "G3_DESIGN_08_V1", "G3_DESIGN_10_V1",
    )
    observations = ({
        "timestamp": T0, "atr": 2.0, "breakout_strength_bucket": "Q2",
        "pdh_distance_bucket": "below", "range_compression_regime": "normal",
        "parkinson_volatility_regime": "normal", "session": "london",
    },)
    occurrences = materialize_occurrences(observations)
    assert len(occurrences) == 1
    assert occurrences[0].strategy_hypothesis_id == "G3_DESIGN_02_V1"
    assert occurrences[0].atr_at_condition == 2.0
    with pytest.raises(ValueError, match="condition-row ATR14"):
        materialize_occurrences(({**observations[0], "atr": math.nan},))


def test_canonical_bars_require_strict_unique_order_without_interpolation() -> None:
    bars = build_canonical_bars(_rows(3))
    assert tuple(x.timestamp for x in bars) == (T0, T0 + timedelta(minutes=1), T0 + timedelta(minutes=2))
    with pytest.raises(ValueError, match="strictly increasing and unique"):
        build_canonical_bars((_rows(2)[1], _rows(2)[0]))


def test_synthetic_tp_barriers_and_cost_are_deterministic() -> None:
    hypothesis = generation3_hypotheses()[0]
    event = materialize_occurrences(({
        "timestamp": T0, "atr": 2.0, "breakout_strength_bucket": "Q2",
        "pdh_distance_bucket": "below", "range_compression_regime": "normal",
        "parkinson_volatility_regime": "normal", "session": "london",
    },))[0]
    rows = list(_rows(3))
    rows[1] = {**rows[1], "low": 97.4}
    result = generation3_historical_backtest_evaluator().evaluate(
        bars=build_canonical_bars(tuple(rows)), events=(event,), hypothesis=hypothesis,
        costs=generation3_cost_scenarios()["S01_SPREAD"],
    )
    trade = result.trades[0]
    assert trade.entry_timestamp == T0 + timedelta(minutes=1)
    assert trade.entry_price == 100.0
    assert trade.take_profit == 97.5
    assert trade.stop_loss == 101.8
    assert trade.transaction_cost_return == 0.00025


def test_missing_next_bar_timeout_and_same_bar_exclusion() -> None:
    hypothesis = generation3_hypotheses()[0]
    event = materialize_occurrences(({
        "timestamp": T0, "atr": 2.0, "breakout_strength_bucket": "Q2",
        "pdh_distance_bucket": "below", "range_compression_regime": "normal",
        "parkinson_volatility_regime": "normal", "session": "london",
    },))[0]
    evaluator = generation3_historical_backtest_evaluator()
    missing = evaluator.evaluate(bars=build_canonical_bars((_rows(1)[0], {**_rows(3)[2]})), events=(event,), hypothesis=hypothesis, costs=generation3_cost_scenarios()["S00_EXPLICIT_ZERO"])
    assert missing.exclusions[0].reason == "missing_next_canonical_bar"
    timeout = evaluator.evaluate(bars=build_canonical_bars(_rows(11)), events=(event,), hypothesis=hypothesis, costs=generation3_cost_scenarios()["S00_EXPLICIT_ZERO"])
    assert timeout.trades[0].exit_reason.value == "TIMEOUT"
    rows = list(_rows(3)); rows[1] = {**rows[1], "high": 102.0, "low": 97.0}
    ambiguous = evaluator.evaluate(bars=build_canonical_bars(tuple(rows)), events=(event,), hypothesis=hypothesis, costs=generation3_cost_scenarios()["S00_EXPLICIT_ZERO"])
    assert ambiguous.exclusions[0].reason == "ambiguous_same_bar_barrier_ordering"


def test_result_mapping_is_pure_and_materializer_schema_ready() -> None:
    payload = build_result_payload(
        hypothesis_results=[],
        runtime_implementation_identity="sha256:" + "1" * 64,
        runtime_input_preflight_identity="sha256:" + "2" * 64,
    )
    assert payload["qualified_hypothesis_count"] == 5
    assert payload["cost_scenarios"] == list(generation3_cost_scenarios())
    assert payload["historical_evaluation_result_identity"].startswith("sha256:")


def test_contract_is_explicit_corrected_generation3() -> None:
    contract = generation3_historical_execution_contract()
    assert contract.direction == -1
    assert contract.entry_timing == "EXACT_T_PLUS_ONE_CANONICAL_SOURCE_INTERVAL_OPEN"
    assert contract.atr_authority == "CONDITION_BAR_ATR14"
    assert contract.take_profit_atr_multiple == 1.25
    assert contract.stop_loss_atr_multiple == 0.90
    assert contract.timeout_bars == 10
    assert contract.collision_policy == "AMBIGUOUS_SAME_BAR_BOTH_HIT_EXCLUDE_EXPLICITLY"
