"""Synthetic-first Generation-3 historical runtime ingress.

This module is a pure construction boundary. It does not read production
inputs, invoke historical evaluation, consume authorization, or write results.
"""

from __future__ import annotations

from datetime import datetime
import math
from typing import Mapping, Sequence

from .fixed_hypothesis_backtest import (
    CanonicalBar,
    FrozenEdgeOccurrence,
    FrozenStrategyHypothesis,
    TransactionCostConfig,
)
from .generation3_historical_evaluation_result_materializer import (
    compute_generation3_historical_evaluation_result_identity,
    validate_generation3_historical_evaluation_result,
)
from .generation3_historical_evaluation_runner import (
    generation3_historical_execution_contract,
)


_BINDINGS = (
    ("G3_DESIGN_02_V1", "CLUSTER_0008", "sha256:f6902571446fb228545a792073cd6fb391f2b4ebc53807163f12b5fe9a74d602", {"breakout_strength_bucket": "Q2", "pdh_distance_bucket": "below"}),
    ("G3_DESIGN_04_V1", "CLUSTER_0007", "sha256:f6326b4515074116580a3e0cc293b525e79987bf9fb9a52e62bae0ff05750505", {"breakout_strength_bucket": "Q3", "range_compression_regime": "expanded", "session": "asia"}),
    ("G3_DESIGN_07_V1", "CLUSTER_0018", "sha256:94a618bbfc95bc6b5acbed754e0bb638bb922595fecb9352b0dfcfee339ac0ad", {"pdh_distance_bucket": "below", "session": "asia"}),
    ("G3_DESIGN_08_V1", "CLUSTER_0002", "sha256:deb389d2cab82302b263a738fa8eec4ca872151dd8e474d59aa20c3628df0fd6", {"parkinson_volatility_regime": "high", "pdh_distance_bucket": "below"}),
    ("G3_DESIGN_10_V1", "CLUSTER_0004", "sha256:dacd2393f861f748754aa198642959d9469b777855ac21c723195d12e3c36992", {"parkinson_volatility_regime": "high", "session": "asia"}),
)
_SESSION = {"Asia": "asia", "London": "london", "NewYork": "new_york"}


def generation3_hypotheses() -> tuple[FrozenStrategyHypothesis, ...]:
    return tuple(
        FrozenStrategyHypothesis(
            strategy_hypothesis_id=hypothesis_id,
            source_edge_id=edge_id,
            source_candidate_identity=identity,
        )
        for hypothesis_id, edge_id, identity, _ in _BINDINGS
    )


def materialize_occurrences(
    observation_rows: Sequence[Mapping[str, object]],
) -> tuple[FrozenEdgeOccurrence, ...]:
    occurrences: list[tuple[int, FrozenEdgeOccurrence]] = []
    for row in observation_rows:
        timestamp = row.get("timestamp")
        if not isinstance(timestamp, datetime):
            raise ValueError("condition timestamp must be an exact datetime")
        atr = row.get("atr")
        if (
            isinstance(atr, bool)
            or not isinstance(atr, (int, float))
            or not math.isfinite(float(atr))
            or float(atr) <= 0
        ):
            raise ValueError("condition-row ATR14 must be finite and positive")
        for order, (hypothesis_id, edge_id, identity, predicates) in enumerate(_BINDINGS):
            if _matches(row, predicates):
                occurrences.append((
                    order,
                    FrozenEdgeOccurrence(
                        strategy_hypothesis_id=hypothesis_id,
                        source_edge_id=edge_id,
                        source_candidate_identity=identity,
                        timestamp=timestamp,
                        atr_at_condition=float(atr),
                    ),
                ))
    occurrences.sort(key=lambda item: (item[1].timestamp, item[0]))
    return tuple(item[1] for item in occurrences)


def build_canonical_bars(
    rows: Sequence[Mapping[str, object]],
) -> tuple[CanonicalBar, ...]:
    bars = tuple(
        CanonicalBar(
            timestamp=row["timestamp"],
            open=row["open"],
            high=row["high"],
            low=row["low"],
            close=row["close"],
        )
        for row in rows
    )
    if any(left.timestamp >= right.timestamp for left, right in zip(bars, bars[1:])):
        raise ValueError("canonical bar timestamps must be strictly increasing and unique")
    return bars


def generation3_cost_scenarios() -> dict[str, TransactionCostConfig]:
    unit = 0.00025
    return {
        "S00_EXPLICIT_ZERO": TransactionCostConfig(),
        "S01_SPREAD": TransactionCostConfig(spread_return=unit),
        "S02_COMMISSION": TransactionCostConfig(commission_return=unit),
        "S03_SLIPPAGE": TransactionCostConfig(slippage_return=unit),
        "S04_FINANCING": TransactionCostConfig(financing_return=unit),
        "S05_JOINT": TransactionCostConfig(
            spread_return=unit,
            commission_return=unit,
            slippage_return=unit,
            financing_return=unit,
        ),
    }


def build_result_payload(
    *,
    hypothesis_results: list[object],
    runtime_implementation_identity: str,
    runtime_input_preflight_identity: str,
) -> dict[str, object]:
    payload: dict[str, object] = {
        "schema_version": 1,
        "strategy_scope": "DIRECTION_QUALIFIED_GENERATION3_FAMILY",
        "qualified_direction": "SHORT",
        "qualified_hypothesis_count": 5,
        "execution_contract_identity": generation3_historical_execution_contract().contract_identity,
        "runtime_implementation_identity": runtime_implementation_identity,
        "runtime_input_preflight_identity": runtime_input_preflight_identity,
        "cost_scenarios": list(generation3_cost_scenarios()),
        "hypothesis_results": hypothesis_results,
    }
    payload["historical_evaluation_result_identity"] = (
        compute_generation3_historical_evaluation_result_identity(payload)
    )
    validate_generation3_historical_evaluation_result(payload)
    return payload


def _matches(row: Mapping[str, object], predicates: Mapping[str, str]) -> bool:
    for column, expected in predicates.items():
        if column not in row or row[column] is None:
            return False
        observed = row[column]
        if column == "session" and isinstance(observed, str):
            observed = _SESSION.get(observed, observed)
        if observed != expected:
            return False
    return True
