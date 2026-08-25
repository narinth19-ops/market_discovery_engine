"""Batch orchestration for Generation-2A normalized strategy research."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Mapping

from src.research.strategy.generation2a_normalized_evaluator import (
    NormalizedEvidence,
    NormalizedTrade,
    classify_normalized_robustness,
    evaluate_normalized_concentration,
    evaluate_normalized_temporal,
)
from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    Generation2ALedgerRow,
)


ZERO = Decimal(0)


@dataclass(frozen=True)
class Generation2AStrategyResult:
    strategy_hypothesis_id: str

    trade_count: int
    normalized_cumulative: Decimal
    normalized_mean: Decimal

    active_year_count: int
    positive_year_count: int
    negative_year_count: int

    first_half: Decimal
    second_half: Decimal
    early: Decimal
    middle: Decimal
    late: Decimal

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    top_one_percent_count: int
    top_five_percent_count: int
    top_one_percent_contribution: Decimal | None
    top_five_percent_contribution: Decimal | None
    cumulative_excluding_top_one_percent: Decimal
    cumulative_excluding_top_five_percent: Decimal

    classification: str


@dataclass(frozen=True)
class Generation2ABatchResult:
    results: tuple[Generation2AStrategyResult, ...]
    generation2b_research_supported: bool


def _parse_timestamp(value: str, name: str) -> datetime:
    try:
        result = datetime.fromisoformat(value)
    except Exception as exc:
        raise ValueError(
            f"{name} must be ISO datetime"
        ) from exc

    if result.tzinfo is not None:
        raise ValueError(
            f"{name} must use canonical timezone-naive UTC"
        )

    return result


def _to_normalized_trade(
    row: Generation2ALedgerRow,
) -> NormalizedTrade:
    return NormalizedTrade(
        signal_timestamp=_parse_timestamp(
            row.signal_timestamp,
            "signal_timestamp",
        ),
        entry_timestamp=_parse_timestamp(
            row.entry_timestamp,
            "entry_timestamp",
        ),
        exit_timestamp=_parse_timestamp(
            row.exit_timestamp,
            "exit_timestamp",
        ),
        normalized_return=row.gross_barrier_return,
    )


def _yearly_normalized_returns(
    trades: tuple[NormalizedTrade, ...],
) -> dict[int, Decimal]:
    yearly: dict[int, Decimal] = {}

    for trade in trades:
        year = trade.signal_timestamp.year
        yearly[year] = (
            yearly.get(year, ZERO)
            + trade.normalized_return
        )

    return yearly


def _evaluate_strategy(
    strategy_id: str,
    rows: tuple[Generation2ALedgerRow, ...],
) -> Generation2AStrategyResult:
    if not rows:
        raise ValueError("strategy ledger must not be empty")

    for row in rows:
        if row.strategy_hypothesis_id != strategy_id:
            raise ValueError("strategy ledger mismatch")

    trades = tuple(
        _to_normalized_trade(row)
        for row in rows
    )

    trade_count = len(trades)

    normalized_cumulative = sum(
        (trade.normalized_return for trade in trades),
        ZERO,
    )

    normalized_mean = (
        normalized_cumulative / Decimal(trade_count)
    )

    yearly = _yearly_normalized_returns(trades)
    temporal = evaluate_normalized_temporal(yearly)

    concentration = evaluate_normalized_concentration(
        trades
    )

    evidence = NormalizedEvidence(
        input_valid=True,
        trade_count=trade_count,
        active_year_count=temporal.active_years,
        normalized_cumulative_positive=(
            normalized_cumulative > ZERO
        ),
        normalized_mean_positive=(
            normalized_mean > ZERO
        ),
        fixed_segments_positive=(
            temporal.early > ZERO
            and temporal.middle > ZERO
            and temporal.late > ZERO
        ),
        second_half_positive=(
            temporal.second_half > ZERO
        ),
        majority_active_years_positive=(
            temporal.positive_years
            * 2
            > temporal.active_years
        ),
        nonpositive_rolling_window_count=(
            temporal.nonpositive_rolling_windows
        ),
        rolling_window_count=(
            temporal.rolling_window_count
        ),
        positive_after_top_one_percent_removal=(
            concentration
            .cumulative_excluding_top_one_percent
            > ZERO
        ),
    )

    classification = classify_normalized_robustness(
        evidence
    )

    return Generation2AStrategyResult(
        strategy_hypothesis_id=strategy_id,
        trade_count=trade_count,
        normalized_cumulative=normalized_cumulative,
        normalized_mean=normalized_mean,
        active_year_count=temporal.active_years,
        positive_year_count=temporal.positive_years,
        negative_year_count=temporal.negative_years,
        first_half=temporal.first_half,
        second_half=temporal.second_half,
        early=temporal.early,
        middle=temporal.middle,
        late=temporal.late,
        nonpositive_rolling_window_count=(
            temporal.nonpositive_rolling_windows
        ),
        rolling_window_count=(
            temporal.rolling_window_count
        ),
        top_one_percent_count=(
            concentration.top_one_percent_count
        ),
        top_five_percent_count=(
            concentration.top_five_percent_count
        ),
        top_one_percent_contribution=(
            concentration
            .top_one_percent_contribution
        ),
        top_five_percent_contribution=(
            concentration
            .top_five_percent_contribution
        ),
        cumulative_excluding_top_one_percent=(
            concentration
            .cumulative_excluding_top_one_percent
        ),
        cumulative_excluding_top_five_percent=(
            concentration
            .cumulative_excluding_top_five_percent
        ),
        classification=classification,
    )


def evaluate_generation2a_batch(
    ledgers: Mapping[
        str,
        tuple[Generation2ALedgerRow, ...],
    ],
) -> Generation2ABatchResult:
    if set(ledgers) != set(
        GENERATION2A_STRATEGY_IDS
    ):
        raise ValueError(
            "batch requires complete Generation-2A family"
        )

    results = tuple(
        _evaluate_strategy(
            strategy_id,
            ledgers[strategy_id],
        )
        for strategy_id in GENERATION2A_STRATEGY_IDS
    )

    return Generation2ABatchResult(
        results=results,
        generation2b_research_supported=any(
            result.classification == "N1"
            for result in results
        ),
    )
