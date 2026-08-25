"""Pure Generation-2B risk-normalized sizing batch evaluator."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping, Sequence

from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    Generation2ALedgerRow,
)
from src.research.strategy.generation2b_risk_normalized_sizing_evaluator import (
    TARGET_RISK_FRACTION,
    Generation2BSizingTrade,
    evaluate_generation2b_sizing_trade,
)


ZERO = Decimal(0)


def _mean(values: tuple[Decimal, ...]) -> Decimal:
    if not values:
        raise ValueError("mean requires at least one value")

    return sum(values, ZERO) / Decimal(len(values))


def _median(values: tuple[Decimal, ...]) -> Decimal:
    if not values:
        raise ValueError("median requires at least one value")

    ordered = sorted(values)
    middle = len(ordered) // 2

    if len(ordered) % 2:
        return ordered[middle]

    return (
        ordered[middle - 1] + ordered[middle]
    ) / Decimal(2)


@dataclass(frozen=True)
class Generation2BSizingStrategyResult:
    strategy_hypothesis_id: str
    trade_count: int

    minimum_position_multiplier: Decimal
    maximum_position_multiplier: Decimal
    mean_position_multiplier: Decimal
    median_position_multiplier: Decimal

    minimum_atr_fraction: Decimal
    maximum_atr_fraction: Decimal
    mean_atr_fraction: Decimal
    median_atr_fraction: Decimal

    normalized_cumulative: Decimal
    normalized_mean: Decimal

    gross_sized_cumulative: Decimal
    gross_sized_mean: Decimal

    def __post_init__(self) -> None:
        if self.strategy_hypothesis_id not in GENERATION2A_STRATEGY_IDS:
            raise ValueError(
                "unknown Generation-2B strategy hypothesis id"
            )

        if (
            isinstance(self.trade_count, bool)
            or not isinstance(self.trade_count, int)
            or self.trade_count <= 0
        ):
            raise ValueError(
                "trade_count must be positive integer"
            )

        for name in (
            "minimum_position_multiplier",
            "maximum_position_multiplier",
            "mean_position_multiplier",
            "median_position_multiplier",
            "minimum_atr_fraction",
            "maximum_atr_fraction",
            "mean_atr_fraction",
            "median_atr_fraction",
            "normalized_cumulative",
            "normalized_mean",
            "gross_sized_cumulative",
            "gross_sized_mean",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")

            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

        for name in (
            "minimum_position_multiplier",
            "maximum_position_multiplier",
            "mean_position_multiplier",
            "median_position_multiplier",
            "minimum_atr_fraction",
            "maximum_atr_fraction",
            "mean_atr_fraction",
            "median_atr_fraction",
        ):
            if getattr(self, name) <= ZERO:
                raise ValueError(f"{name} must be positive")


@dataclass(frozen=True)
class Generation2BSizingBatchResult:
    target_risk_fraction: Decimal
    results: tuple[Generation2BSizingStrategyResult, ...]

    def __post_init__(self) -> None:
        if self.target_risk_fraction != TARGET_RISK_FRACTION:
            raise ValueError(
                "target risk fraction must match frozen Generation-2B contract"
            )

        observed = tuple(
            result.strategy_hypothesis_id
            for result in self.results
        )

        if observed != GENERATION2A_STRATEGY_IDS:
            raise ValueError(
                "batch results must match exact Generation-2B family"
            )


def _evaluate_strategy(
    strategy_hypothesis_id: str,
    rows: Sequence[Generation2ALedgerRow],
) -> Generation2BSizingStrategyResult:
    if not rows:
        raise ValueError(
            "Generation-2B strategy ledger must not be empty"
        )

    sized = []

    for row in rows:
        if row.strategy_hypothesis_id != strategy_hypothesis_id:
            raise ValueError(
                "ledger row strategy identity mismatch"
            )

        sized.append(
            evaluate_generation2b_sizing_trade(
                Generation2BSizingTrade(
                    entry_price=row.entry_price,
                    atr_at_signal=row.atr_at_signal,
                    gross_price_return=row.gross_price_return,
                    gross_barrier_return=row.gross_barrier_return,
                )
            )
        )

    sized_tuple = tuple(sized)

    position_multipliers = tuple(
        trade.position_multiplier
        for trade in sized_tuple
    )
    atr_fractions = tuple(
        trade.atr_fraction
        for trade in sized_tuple
    )
    sized_returns = tuple(
        trade.gross_sized_return
        for trade in sized_tuple
    )

    normalized_returns = tuple(
        row.gross_barrier_return
        for row in rows
    )

    normalized_cumulative = sum(
        normalized_returns,
        ZERO,
    )
    gross_sized_cumulative = sum(
        sized_returns,
        ZERO,
    )

    normalized_mean = (
        normalized_cumulative
        / Decimal(len(normalized_returns))
    )
    gross_sized_mean = (
        gross_sized_cumulative
        / Decimal(len(sized_returns))
    )

    expected_sized_cumulative = (
        normalized_cumulative
        * TARGET_RISK_FRACTION
    )

    expected_sized_mean = (
        normalized_mean
        * TARGET_RISK_FRACTION
    )

    if gross_sized_cumulative != expected_sized_cumulative:
        raise ValueError(
            "Generation-2B cumulative sized return "
            "does not reconcile to normalized outcome"
        )

    if gross_sized_mean != expected_sized_mean:
        raise ValueError(
            "Generation-2B mean sized return "
            "does not reconcile to normalized outcome"
        )

    return Generation2BSizingStrategyResult(
        strategy_hypothesis_id=strategy_hypothesis_id,
        trade_count=len(rows),
        minimum_position_multiplier=min(
            position_multipliers
        ),
        maximum_position_multiplier=max(
            position_multipliers
        ),
        mean_position_multiplier=_mean(
            position_multipliers
        ),
        median_position_multiplier=_median(
            position_multipliers
        ),
        minimum_atr_fraction=min(
            atr_fractions
        ),
        maximum_atr_fraction=max(
            atr_fractions
        ),
        mean_atr_fraction=_mean(
            atr_fractions
        ),
        median_atr_fraction=_median(
            atr_fractions
        ),
        normalized_cumulative=normalized_cumulative,
        normalized_mean=normalized_mean,
        gross_sized_cumulative=gross_sized_cumulative,
        gross_sized_mean=gross_sized_mean,
    )


def evaluate_generation2b_sizing_batch(
    ledgers: Mapping[
        str,
        Sequence[Generation2ALedgerRow],
    ],
) -> Generation2BSizingBatchResult:
    observed = set(ledgers)
    expected = set(GENERATION2A_STRATEGY_IDS)

    if observed != expected:
        raise ValueError(
            "batch requires complete Generation-2B family"
        )

    results = tuple(
        _evaluate_strategy(
            strategy_hypothesis_id,
            ledgers[strategy_hypothesis_id],
        )
        for strategy_hypothesis_id
        in GENERATION2A_STRATEGY_IDS
    )

    return Generation2BSizingBatchResult(
        target_risk_fraction=TARGET_RISK_FRACTION,
        results=results,
    )
