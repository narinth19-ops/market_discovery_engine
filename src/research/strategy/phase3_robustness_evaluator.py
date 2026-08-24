"""Pure evaluators for the frozen Phase-3 robustness protocol."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
import math


@dataclass(frozen=True)
class RobustnessTrade:
    signal_timestamp: datetime
    entry_timestamp: datetime
    exit_timestamp: datetime
    gross_return: Decimal

    def __post_init__(self) -> None:
        if self.signal_timestamp >= self.entry_timestamp:
            raise ValueError("signal timestamp must precede entry")
        if self.entry_timestamp > self.exit_timestamp:
            raise ValueError("entry timestamp must not follow exit")
        if not self.gross_return.is_finite():
            raise ValueError("gross return must be finite")


@dataclass(frozen=True)
class CostLevelResult:
    cost: Decimal
    net_returns: tuple[Decimal, ...]
    net_cumulative: Decimal
    mean_net: Decimal | None
    median_net: Decimal | None
    win_rate: Decimal | None
    profit_factor: Decimal | str | None
    maximum_drawdown: Decimal


@dataclass(frozen=True)
class ConcentrationResult:
    largest_positive_contribution: Decimal | None
    top_one_percent_count: int
    top_five_percent_count: int
    top_one_percent_contribution: Decimal | None
    top_five_percent_contribution: Decimal | None
    cumulative_excluding_top_one_percent: Decimal
    cumulative_excluding_top_five_percent: Decimal


@dataclass(frozen=True)
class PathResult:
    maximum_drawdown: Decimal
    maximum_drawdown_duration: int
    longest_losing_streak: int
    final_drawdown_censored: bool


@dataclass(frozen=True)
class OverlapResult:
    signal_jaccard: Decimal
    entry_jaccard: Decimal
    exposure_minute_jaccard: Decimal
    exposure_intersection_over_smaller: Decimal


@dataclass(frozen=True)
class RobustnessEvidence:
    input_valid: bool
    trade_count: int
    active_year_count: int
    gross_cumulative_positive: bool
    gross_mean_positive: bool
    positive_at_any_positive_cost: bool
    fixed_segments_positive: bool
    second_half_positive: bool
    majority_active_years_positive: bool
    nonpositive_rolling_window_count: int
    rolling_window_count: int
    positive_after_top_one_percent_removal: bool
    independent_cost_reference_available: bool
    positive_at_independent_cost_reference: bool


def _median(values: tuple[Decimal, ...]) -> Decimal | None:
    if not values:
        return None
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / Decimal(2)


def _profit_factor(values: tuple[Decimal, ...]) -> Decimal | str | None:
    positive = sum((x for x in values if x > 0), Decimal(0))
    negative = abs(sum((x for x in values if x < 0), Decimal(0)))
    if negative == 0:
        return "INF" if positive > 0 else None
    return positive / negative


def evaluate_path(trades: tuple[RobustnessTrade, ...]) -> PathResult:
    path = peak = maximum_drawdown = Decimal(0)
    duration = maximum_duration = losing = longest_losing = 0
    for trade in trades:
        value = trade.gross_return
        path += value
        if path >= peak:
            peak = path
            duration = 0
        else:
            duration += 1
            maximum_duration = max(maximum_duration, duration)
        maximum_drawdown = max(maximum_drawdown, peak - path)
        if value < 0:
            losing += 1
            longest_losing = max(longest_losing, losing)
        else:
            losing = 0
    return PathResult(
        maximum_drawdown,
        maximum_duration,
        longest_losing,
        path < peak,
    )


def evaluate_cost_level(
    trades: tuple[RobustnessTrade, ...], cost: Decimal
) -> CostLevelResult:
    if not cost.is_finite() or cost < 0:
        raise ValueError("cost must be finite and non-negative")
    values = tuple(trade.gross_return - cost for trade in trades)
    cumulative = sum(values, Decimal(0))
    mean = cumulative / Decimal(len(values)) if values else None
    shifted = tuple(
        RobustnessTrade(t.signal_timestamp, t.entry_timestamp, t.exit_timestamp, v)
        for t, v in zip(trades, values)
    )
    return CostLevelResult(
        cost,
        values,
        cumulative,
        mean,
        _median(values),
        Decimal(sum(x > 0 for x in values)) / Decimal(len(values)) if values else None,
        _profit_factor(values),
        evaluate_path(shifted).maximum_drawdown,
    )


def evaluate_trade_concentration(
    trades: tuple[RobustnessTrade, ...],
) -> ConcentrationResult:
    ordered = sorted(
        enumerate(trades),
        key=lambda item: (
            -item[1].gross_return,
            item[1].signal_timestamp,
            item[1].entry_timestamp,
            item[0],
        ),
    )
    count = len(trades)
    one = math.ceil(count * 0.01) if count else 0
    five = math.ceil(count * 0.05) if count else 0
    total = sum((trade.gross_return for trade in trades), Decimal(0))
    positive = sum((trade.gross_return for trade in trades if trade.gross_return > 0), Decimal(0))

    def contribution(k: int) -> Decimal | None:
        if positive == 0:
            return None
        return sum((item[1].gross_return for item in ordered[:k]), Decimal(0)) / positive

    largest = ordered[0][1].gross_return / positive if ordered and positive else None
    return ConcentrationResult(
        largest,
        one,
        five,
        contribution(one),
        contribution(five),
        total - sum((item[1].gross_return for item in ordered[:one]), Decimal(0)),
        total - sum((item[1].gross_return for item in ordered[:five]), Decimal(0)),
    )


def _jaccard(left: set[datetime], right: set[datetime]) -> Decimal:
    union = left | right
    return Decimal(len(left & right)) / Decimal(len(union)) if union else Decimal(0)


def _exposure(trades: tuple[RobustnessTrade, ...]) -> set[datetime]:
    result: set[datetime] = set()
    for trade in trades:
        value = trade.entry_timestamp
        while value <= trade.exit_timestamp:
            result.add(value)
            value += timedelta(minutes=1)
    return result


def pairwise_overlap(
    left: tuple[RobustnessTrade, ...], right: tuple[RobustnessTrade, ...]
) -> OverlapResult:
    left_signal = {x.signal_timestamp for x in left}
    right_signal = {x.signal_timestamp for x in right}
    left_entry = {x.entry_timestamp for x in left}
    right_entry = {x.entry_timestamp for x in right}
    left_exposure, right_exposure = _exposure(left), _exposure(right)
    smaller = min(len(left_exposure), len(right_exposure))
    intersection = len(left_exposure & right_exposure)
    return OverlapResult(
        _jaccard(left_signal, right_signal),
        _jaccard(left_entry, right_entry),
        _jaccard(left_exposure, right_exposure),
        Decimal(intersection) / Decimal(smaller) if smaller else Decimal(0),
    )


def classify_robustness(evidence: RobustnessEvidence) -> str:
    if not evidence.input_valid or evidence.trade_count < 30 or evidence.active_year_count < 3:
        return "R6"
    if (
        not evidence.gross_cumulative_positive
        or not evidence.gross_mean_positive
        or not evidence.positive_at_any_positive_cost
    ):
        return "R5"
    if (
        not evidence.fixed_segments_positive
        or not evidence.second_half_positive
        or not evidence.majority_active_years_positive
        or evidence.nonpositive_rolling_window_count * 2
        >= evidence.rolling_window_count
    ):
        return "R3"
    if not evidence.positive_after_top_one_percent_removal:
        return "R4"
    if (
        evidence.independent_cost_reference_available
        and evidence.positive_at_independent_cost_reference
    ):
        return "R1"
    return "R2"
