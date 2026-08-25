"""Observed robustness projection for Generation-2B sized returns."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Sequence

from .generation2a_normalized_evaluator import (
    NormalizedEvidence,
    NormalizedTrade,
    classify_normalized_robustness,
    evaluate_normalized_concentration,
    evaluate_normalized_temporal,
)
from .generation2a_normalized_ledger_ingress import (
    Generation2ALedgerRow,
)
from .generation2b_risk_normalized_sizing_evaluator import (
    Generation2BSizingTrade,
    evaluate_generation2b_sizing_trade,
)


ZERO = Decimal(0)


@dataclass(frozen=True)
class Generation2BRobustnessProjection:
    strategy_hypothesis_id: str
    classification: str

    trade_count: int

    gross_sized_cumulative: Decimal
    gross_sized_mean: Decimal

    positive_year_count: int
    negative_year_count: int
    active_year_count: int

    early: Decimal
    middle: Decimal
    late: Decimal
    second_half: Decimal

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    top_one_percent_count: int
    top_one_percent_contribution: Decimal
    cumulative_excluding_top_one_percent: Decimal


def _timestamp(value: str) -> datetime:
    try:
        result = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            "invalid Generation-2B signal timestamp"
        ) from exc

    return result


def project_generation2b_robustness(
    *,
    strategy_hypothesis_id: str,
    rows: Sequence[Generation2ALedgerRow],
) -> Generation2BRobustnessProjection:
    if not rows:
        raise ValueError(
            "Generation-2B robustness projection requires rows"
        )

    sized_trades: list[NormalizedTrade] = []
    yearly: dict[int, Decimal] = {}

    for row in rows:
        if row.strategy_hypothesis_id != strategy_hypothesis_id:
            raise ValueError(
                "Generation-2B robustness row strategy identity mismatch"
            )

        sized = evaluate_generation2b_sizing_trade(
            Generation2BSizingTrade(
                entry_price=row.entry_price,
                atr_at_signal=row.atr_at_signal,
                gross_price_return=row.gross_price_return,
                gross_barrier_return=row.gross_barrier_return,
            )
        )

        trade = NormalizedTrade(
            signal_timestamp=row.signal_timestamp,
            entry_timestamp=row.entry_timestamp,
            exit_timestamp=row.exit_timestamp,
            normalized_return=sized.gross_sized_return,
        )
        sized_trades.append(trade)

        year = _timestamp(row.signal_timestamp).year
        yearly[year] = (
            yearly.get(year, ZERO)
            + sized.gross_sized_return
        )

    trades = tuple(sized_trades)

    gross_sized_cumulative = sum(
        (
            trade.normalized_return
            for trade in trades
        ),
        ZERO,
    )
    gross_sized_mean = (
        gross_sized_cumulative
        / Decimal(len(trades))
    )

    temporal = evaluate_normalized_temporal(yearly)
    concentration = evaluate_normalized_concentration(
        trades
    )

    evidence = NormalizedEvidence(
        input_valid=True,
        trade_count=len(trades),
        active_year_count=temporal.active_years,
        normalized_cumulative_positive=(
            gross_sized_cumulative > ZERO
        ),
        normalized_mean_positive=(
            gross_sized_mean > ZERO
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
            > temporal.active_years / 2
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

    top_one_percent_contribution = (
        concentration.top_one_percent_contribution
    )

    if top_one_percent_contribution is None:
        top_one_percent_contribution = ZERO

    return Generation2BRobustnessProjection(
        strategy_hypothesis_id=strategy_hypothesis_id,
        classification=classification,
        trade_count=len(trades),
        gross_sized_cumulative=gross_sized_cumulative,
        gross_sized_mean=gross_sized_mean,
        positive_year_count=temporal.positive_years,
        negative_year_count=temporal.negative_years,
        active_year_count=temporal.active_years,
        early=temporal.early,
        middle=temporal.middle,
        late=temporal.late,
        second_half=temporal.second_half,
        nonpositive_rolling_window_count=(
            temporal.nonpositive_rolling_windows
        ),
        rolling_window_count=(
            temporal.rolling_window_count
        ),
        top_one_percent_count=(
            concentration.top_one_percent_count
        ),
        top_one_percent_contribution=(
            top_one_percent_contribution
        ),
        cumulative_excluding_top_one_percent=(
            concentration
            .cumulative_excluding_top_one_percent
        ),
    )
