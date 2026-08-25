"""Pure evaluators for Generation-2A normalized strategy research."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Mapping

from src.research.strategy.phase3_robustness_evaluator import (
    ConcentrationResult,
    RobustnessTrade,
    evaluate_trade_concentration,
)


ZERO = Decimal(0)

EVALUATION_YEARS = tuple(range(2016, 2027))

FIRST_HALF_YEARS = tuple(range(2016, 2021))
SECOND_HALF_YEARS = tuple(range(2021, 2027))

FIXED_SEGMENTS = {
    "EARLY": tuple(range(2015, 2019)),
    "MIDDLE": tuple(range(2019, 2023)),
    "LATE": tuple(range(2023, 2027)),
}

ROLLING_WINDOWS = tuple(
    tuple(range(start, start + 3))
    for start in range(2016, 2025)
)


@dataclass(frozen=True)
class NormalizedTrade:
    signal_timestamp: datetime
    entry_timestamp: datetime
    exit_timestamp: datetime
    normalized_return: Decimal

    def __post_init__(self) -> None:
        if self.signal_timestamp >= self.entry_timestamp:
            raise ValueError(
                "signal timestamp must precede entry"
            )

        if self.entry_timestamp > self.exit_timestamp:
            raise ValueError(
                "entry timestamp must not follow exit"
            )

        if not isinstance(
            self.normalized_return,
            Decimal,
        ):
            raise TypeError(
                "normalized return must be Decimal"
            )

        if not self.normalized_return.is_finite():
            raise ValueError(
                "normalized return must be finite"
            )


@dataclass(frozen=True)
class NormalizedTemporalResult:
    active_years: int
    positive_years: int
    negative_years: int

    first_half: Decimal
    second_half: Decimal

    early: Decimal
    middle: Decimal
    late: Decimal

    nonpositive_rolling_windows: int
    rolling_window_count: int


@dataclass(frozen=True)
class NormalizedEvidence:
    input_valid: bool
    trade_count: int
    active_year_count: int

    normalized_cumulative_positive: bool
    normalized_mean_positive: bool

    fixed_segments_positive: bool
    second_half_positive: bool
    majority_active_years_positive: bool

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    positive_after_top_one_percent_removal: bool

    def __post_init__(self) -> None:
        if self.trade_count < 0:
            raise ValueError(
                "trade_count must be non-negative"
            )

        if self.active_year_count < 0:
            raise ValueError(
                "active_year_count must be non-negative"
            )

        if self.nonpositive_rolling_window_count < 0:
            raise ValueError(
                "nonpositive rolling window count must be non-negative"
            )

        if self.rolling_window_count < 0:
            raise ValueError(
                "rolling window count must be non-negative"
            )

        if (
            self.nonpositive_rolling_window_count
            > self.rolling_window_count
        ):
            raise ValueError(
                "nonpositive rolling windows cannot exceed total windows"
            )


def _sum_years(
    yearly: Mapping[int, Decimal],
    years: tuple[int, ...],
) -> Decimal:
    return sum(
        (
            yearly.get(year, ZERO)
            for year in years
        ),
        ZERO,
    )


def evaluate_normalized_temporal(
    yearly: Mapping[int, Decimal],
) -> NormalizedTemporalResult:
    normalized: dict[int, Decimal] = {}

    for year, value in yearly.items():
        if not isinstance(year, int):
            raise TypeError(
                "year keys must be integers"
            )

        if not isinstance(value, Decimal):
            raise TypeError(
                "yearly normalized returns must be Decimal"
            )

        if not value.is_finite():
            raise ValueError(
                "yearly normalized returns must be finite"
            )

        normalized[year] = value

    active = tuple(
        year
        for year in EVALUATION_YEARS
        if year in normalized
    )

    positive = tuple(
        year
        for year in active
        if normalized[year] > ZERO
    )

    negative = tuple(
        year
        for year in active
        if normalized[year] < ZERO
    )

    first_half = _sum_years(
        normalized,
        FIRST_HALF_YEARS,
    )

    second_half = _sum_years(
        normalized,
        SECOND_HALF_YEARS,
    )

    segments = {
        name: _sum_years(
            normalized,
            years,
        )
        for name, years in FIXED_SEGMENTS.items()
    }

    rolling_values = tuple(
        _sum_years(
            normalized,
            window,
        )
        for window in ROLLING_WINDOWS
    )

    return NormalizedTemporalResult(
        active_years=len(active),
        positive_years=len(positive),
        negative_years=len(negative),
        first_half=first_half,
        second_half=second_half,
        early=segments["EARLY"],
        middle=segments["MIDDLE"],
        late=segments["LATE"],
        nonpositive_rolling_windows=sum(
            value <= ZERO
            for value in rolling_values
        ),
        rolling_window_count=len(
            ROLLING_WINDOWS
        ),
    )


def evaluate_normalized_concentration(
    trades: tuple[NormalizedTrade, ...],
) -> ConcentrationResult:
    phase3_trades = tuple(
        RobustnessTrade(
            signal_timestamp=trade.signal_timestamp,
            entry_timestamp=trade.entry_timestamp,
            exit_timestamp=trade.exit_timestamp,
            gross_return=trade.normalized_return,
        )
        for trade in trades
    )

    return evaluate_trade_concentration(
        phase3_trades
    )


def classify_normalized_robustness(
    evidence: NormalizedEvidence,
) -> str:
    # Frozen precedence:
    # N5 -> N4 -> N2 -> N3 -> N1

    if (
        not evidence.input_valid
        or evidence.trade_count < 30
        or evidence.active_year_count < 3
    ):
        return "N5"

    if (
        not evidence.normalized_cumulative_positive
        or not evidence.normalized_mean_positive
    ):
        return "N4"

    if (
        not evidence.fixed_segments_positive
        or not evidence.second_half_positive
        or not evidence.majority_active_years_positive
        or (
            evidence.nonpositive_rolling_window_count
            * 2
            >= evidence.rolling_window_count
        )
    ):
        return "N2"

    if (
        not evidence
        .positive_after_top_one_percent_removal
    ):
        return "N3"

    return "N1"
