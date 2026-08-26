from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)


GENERATION2C_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS


@dataclass(frozen=True)
class ExposureTrade:
    strategy_id: str
    entry_timestamp: datetime
    exit_timestamp: datetime
    position_multiplier: Decimal
    signal_timestamp: datetime | None = None

    def __post_init__(self) -> None:
        if self.strategy_id not in GENERATION2C_STRATEGY_IDS:
            raise ValueError(
                "unknown Generation-2C strategy id"
            )

        if self.entry_timestamp > self.exit_timestamp:
            raise ValueError("entry timestamp must not follow exit")

        if not self.position_multiplier.is_finite():
            raise ValueError("position multiplier must be finite")

        if self.signal_timestamp is not None:
            if not isinstance(
                self.signal_timestamp,
                datetime,
            ):
                raise TypeError(
                    "signal_timestamp must be datetime or None"
                )

            if self.signal_timestamp >= self.entry_timestamp:
                raise ValueError(
                    "signal timestamp must precede entry"
                )


@dataclass(frozen=True)
class ExposureMinuteResult:
    active_trade_count: int
    active_strategy_count: int
    summed_position_multiplier: Decimal
    maximum_position_multiplier: Decimal
    active_strategy_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not isinstance(self.active_strategy_ids, tuple):
            raise TypeError("active_strategy_ids must be tuple")

        if any(
            not isinstance(strategy_id, str)
            for strategy_id in self.active_strategy_ids
        ):
            raise TypeError(
                "active_strategy_ids must contain str"
            )

        if self.active_strategy_ids != tuple(
            sorted(self.active_strategy_ids)
        ):
            raise ValueError(
                "active_strategy_ids must use canonical ordering"
            )

        if len(self.active_strategy_ids) != len(
            set(self.active_strategy_ids)
        ):
            raise ValueError(
                "active_strategy_ids must be unique"
            )

        if (
            self.active_strategy_ids
            and len(self.active_strategy_ids)
            != self.active_strategy_count
        ):
            raise ValueError(
                "active_strategy_ids count mismatch"
            )


def build_exposure_minutes(
    trades: tuple[ExposureTrade, ...],
) -> set[datetime]:
    minutes: set[datetime] = set()

    for trade in trades:
        current = trade.entry_timestamp

        while current <= trade.exit_timestamp:
            minutes.add(current)
            current += timedelta(minutes=1)

    return minutes


def aggregate_concurrent_exposure(
    trades: tuple[ExposureTrade, ...],
) -> dict[datetime, ExposureMinuteResult]:
    exposure: dict[datetime, ExposureMinuteResult] = {}

    if not trades:
        return exposure

    events: dict[datetime, tuple[list[int], list[int]]] = {}
    trade_values: list[tuple[str, Decimal]] = []

    for trade_index, trade in enumerate(trades):
        trade_values.append(
            (trade.strategy_id, trade.position_multiplier)
        )

        entry_events = events.setdefault(
            trade.entry_timestamp,
            ([], []),
        )
        entry_events[0].append(trade_index)

        exit_events = events.setdefault(
            trade.exit_timestamp,
            ([], []),
        )
        exit_events[1].append(trade_index)

    active_trade_indexes: set[int] = set()
    active_strategy_counts: dict[str, int] = defaultdict(int)
    ordered_event_minutes = sorted(events)

    def build_minute_result() -> ExposureMinuteResult:
        ordered_active_values = tuple(
            trade_values[trade_index]
            for trade_index in sorted(active_trade_indexes)
        )
        multipliers = tuple(
            multiplier
            for _, multiplier in ordered_active_values
        )
        active_strategy_ids = tuple(
            sorted(active_strategy_counts)
        )

        return ExposureMinuteResult(
            active_trade_count=len(ordered_active_values),
            active_strategy_count=len(active_strategy_ids),
            summed_position_multiplier=sum(
                multipliers,
                Decimal(0),
            ),
            maximum_position_multiplier=max(multipliers),
            active_strategy_ids=active_strategy_ids,
        )

    for event_index, event_minute in enumerate(
        ordered_event_minutes
    ):
        entry_indexes, exit_indexes = events[event_minute]

        for trade_index in entry_indexes:
            strategy_id, multiplier = trade_values[trade_index]
            active_trade_indexes.add(trade_index)
            active_strategy_counts[strategy_id] += 1

        exposure[event_minute] = build_minute_result()

        for trade_index in exit_indexes:
            strategy_id, _ = trade_values[trade_index]
            active_trade_indexes.remove(trade_index)
            active_strategy_counts[strategy_id] -= 1

            if active_strategy_counts[strategy_id] == 0:
                del active_strategy_counts[strategy_id]

        if event_index + 1 == len(ordered_event_minutes):
            continue

        next_event_minute = ordered_event_minutes[event_index + 1]
        minute = event_minute + timedelta(minutes=1)

        if not active_trade_indexes:
            continue

        interval_result = build_minute_result()

        while minute < next_event_minute:
            exposure[minute] = interval_result
            minute += timedelta(minutes=1)

    return exposure


def verify_position_multiplier_identity(
    *,
    atr_fraction: Decimal,
    position_multiplier: Decimal,
    target_risk_fraction: Decimal,
) -> bool:
    if not atr_fraction.is_finite():
        raise ValueError("atr fraction must be finite")

    if atr_fraction <= Decimal("0"):
        raise ValueError("atr fraction must be positive")

    if not position_multiplier.is_finite():
        raise ValueError("position multiplier must be finite")

    if not target_risk_fraction.is_finite():
        raise ValueError("target risk fraction must be finite")

    expected = target_risk_fraction / atr_fraction

    if position_multiplier != expected:
        raise ValueError(
            "position multiplier identity mismatch"
        )

    return True

GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY = (
    "4afa59595084a5cf4065dcb38e4216fbd5916cb507a52ec3186bae403dad7393"
)

GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY = (
    "2b1fe1fa2fb312d3a1271fe7434935e8b829b723edd647ab0ebb24371daec31f"
)

GENERATION2C_TARGET_RISK_FRACTION = Decimal("0.001")


def verify_generation2c_upstream_authority(
    *,
    semantic_identity: str,
    artifact_identity: str,
    target_risk_fraction: Decimal,
) -> bool:
    """Verify the exact frozen Generation-2B authority consumed by G2C."""

    if not isinstance(semantic_identity, str):
        raise TypeError("semantic_identity must be str")

    if (
        semantic_identity
        != GENERATION2C_FROZEN_G2B_SEMANTIC_IDENTITY
    ):
        raise ValueError(
            "Generation-2B semantic authority identity mismatch"
        )

    if not isinstance(artifact_identity, str):
        raise TypeError("artifact_identity must be str")

    if (
        artifact_identity
        != GENERATION2C_FROZEN_G2B_ARTIFACT_IDENTITY
    ):
        raise ValueError(
            "Generation-2B artifact byte identity mismatch"
        )

    if not isinstance(target_risk_fraction, Decimal):
        raise TypeError(
            "target_risk_fraction must be Decimal"
        )

    if not target_risk_fraction.is_finite():
        raise ValueError(
            "target_risk_fraction must be finite"
        )

    if (
        target_risk_fraction
        != GENERATION2C_TARGET_RISK_FRACTION
    ):
        raise ValueError(
            "Generation-2C target risk fraction mismatch"
        )

    return True


@dataclass(frozen=True)
class Generation2CDistributionSummary:
    minimum: Decimal
    median: Decimal
    mean: Decimal
    p75: Decimal
    p90: Decimal
    p95: Decimal
    p99: Decimal
    p999: Decimal
    maximum: Decimal


@dataclass(frozen=True)
class Generation2CFamilyConcurrencyResult:
    exposure_minute_count: int

    active_trade_count: Generation2CDistributionSummary
    active_strategy_count: Generation2CDistributionSummary
    summed_position_multiplier: Generation2CDistributionSummary
    maximum_position_multiplier: Generation2CDistributionSummary
    simultaneous_full_atr_risk_fraction: Generation2CDistributionSummary

    active_strategy_ge_2_count: int
    active_strategy_ge_3_count: int
    active_strategy_ge_5_count: int
    active_strategy_eq_9_count: int

    active_strategy_ge_2_share: Decimal
    active_strategy_ge_3_share: Decimal
    active_strategy_ge_5_share: Decimal
    active_strategy_eq_9_share: Decimal

    summed_multiplier_ge_5_count: int
    summed_multiplier_ge_10_count: int
    summed_multiplier_ge_20_count: int
    summed_multiplier_ge_30_count: int

    summed_multiplier_ge_5_share: Decimal
    summed_multiplier_ge_10_share: Decimal
    summed_multiplier_ge_20_share: Decimal
    summed_multiplier_ge_30_share: Decimal


def compute_generation2c_quantile(
    values: tuple[Decimal, ...],
    q: Decimal,
) -> Decimal:
    if not values:
        raise ValueError(
            "quantile requires at least one value"
        )

    if not isinstance(q, Decimal):
        raise TypeError(
            "quantile fraction must be Decimal"
        )

    if not q.is_finite():
        raise ValueError(
            "quantile fraction must be finite"
        )

    if q < Decimal(0) or q > Decimal(1):
        raise ValueError(
            "quantile fraction must be between 0 and 1"
        )

    ordered = tuple(sorted(values))

    if len(ordered) == 1:
        return ordered[0]

    h = q * Decimal(len(ordered) - 1)

    lower_index = int(
        h.to_integral_value(
            rounding="ROUND_FLOOR"
        )
    )
    upper_index = int(
        h.to_integral_value(
            rounding="ROUND_CEILING"
        )
    )

    if lower_index == upper_index:
        return ordered[lower_index]

    fraction = h - Decimal(lower_index)

    return (
        ordered[lower_index]
        + fraction
        * (
            ordered[upper_index]
            - ordered[lower_index]
        )
    )


def _summarize_generation2c_distribution(
    values: tuple[Decimal, ...],
) -> Generation2CDistributionSummary:
    if not values:
        raise ValueError(
            "distribution requires at least one value"
        )

    return Generation2CDistributionSummary(
        minimum=min(values),
        median=compute_generation2c_quantile(
            values,
            Decimal("0.5"),
        ),
        mean=(
            sum(values, Decimal(0))
            / Decimal(len(values))
        ),
        p75=compute_generation2c_quantile(
            values,
            Decimal("0.75"),
        ),
        p90=compute_generation2c_quantile(
            values,
            Decimal("0.90"),
        ),
        p95=compute_generation2c_quantile(
            values,
            Decimal("0.95"),
        ),
        p99=compute_generation2c_quantile(
            values,
            Decimal("0.99"),
        ),
        p999=compute_generation2c_quantile(
            values,
            Decimal("0.999"),
        ),
        maximum=max(values),
    )


def summarize_generation2c_family_concurrency(
    exposure: dict[datetime, ExposureMinuteResult],
) -> Generation2CFamilyConcurrencyResult:
    if not exposure:
        raise ValueError(
            "family exposure must not be empty"
        )

    ordered = tuple(
        exposure[minute]
        for minute in sorted(exposure)
    )

    active_trade_counts = tuple(
        Decimal(item.active_trade_count)
        for item in ordered
    )
    active_strategy_counts = tuple(
        Decimal(item.active_strategy_count)
        for item in ordered
    )
    summed_multipliers = tuple(
        item.summed_position_multiplier
        for item in ordered
    )
    maximum_multipliers = tuple(
        item.maximum_position_multiplier
        for item in ordered
    )
    simultaneous_risk = tuple(
        Decimal(item.active_trade_count)
        * GENERATION2C_TARGET_RISK_FRACTION
        for item in ordered
    )

    total = len(ordered)
    denominator = Decimal(total)

    active_strategy_ge_2_count = sum(
        item.active_strategy_count >= 2
        for item in ordered
    )
    active_strategy_ge_3_count = sum(
        item.active_strategy_count >= 3
        for item in ordered
    )
    active_strategy_ge_5_count = sum(
        item.active_strategy_count >= 5
        for item in ordered
    )
    active_strategy_eq_9_count = sum(
        item.active_strategy_count == 9
        for item in ordered
    )

    summed_multiplier_ge_5_count = sum(
        item.summed_position_multiplier
        >= Decimal("5")
        for item in ordered
    )
    summed_multiplier_ge_10_count = sum(
        item.summed_position_multiplier
        >= Decimal("10")
        for item in ordered
    )
    summed_multiplier_ge_20_count = sum(
        item.summed_position_multiplier
        >= Decimal("20")
        for item in ordered
    )
    summed_multiplier_ge_30_count = sum(
        item.summed_position_multiplier
        >= Decimal("30")
        for item in ordered
    )

    return Generation2CFamilyConcurrencyResult(
        exposure_minute_count=total,
        active_trade_count=(
            _summarize_generation2c_distribution(
                active_trade_counts
            )
        ),
        active_strategy_count=(
            _summarize_generation2c_distribution(
                active_strategy_counts
            )
        ),
        summed_position_multiplier=(
            _summarize_generation2c_distribution(
                summed_multipliers
            )
        ),
        maximum_position_multiplier=(
            _summarize_generation2c_distribution(
                maximum_multipliers
            )
        ),
        simultaneous_full_atr_risk_fraction=(
            _summarize_generation2c_distribution(
                simultaneous_risk
            )
        ),
        active_strategy_ge_2_count=(
            active_strategy_ge_2_count
        ),
        active_strategy_ge_3_count=(
            active_strategy_ge_3_count
        ),
        active_strategy_ge_5_count=(
            active_strategy_ge_5_count
        ),
        active_strategy_eq_9_count=(
            active_strategy_eq_9_count
        ),
        active_strategy_ge_2_share=(
            Decimal(active_strategy_ge_2_count)
            / denominator
        ),
        active_strategy_ge_3_share=(
            Decimal(active_strategy_ge_3_count)
            / denominator
        ),
        active_strategy_ge_5_share=(
            Decimal(active_strategy_ge_5_count)
            / denominator
        ),
        active_strategy_eq_9_share=(
            Decimal(active_strategy_eq_9_count)
            / denominator
        ),
        summed_multiplier_ge_5_count=(
            summed_multiplier_ge_5_count
        ),
        summed_multiplier_ge_10_count=(
            summed_multiplier_ge_10_count
        ),
        summed_multiplier_ge_20_count=(
            summed_multiplier_ge_20_count
        ),
        summed_multiplier_ge_30_count=(
            summed_multiplier_ge_30_count
        ),
        summed_multiplier_ge_5_share=(
            Decimal(summed_multiplier_ge_5_count)
            / denominator
        ),
        summed_multiplier_ge_10_share=(
            Decimal(summed_multiplier_ge_10_count)
            / denominator
        ),
        summed_multiplier_ge_20_share=(
            Decimal(summed_multiplier_ge_20_count)
            / denominator
        ),
        summed_multiplier_ge_30_share=(
            Decimal(summed_multiplier_ge_30_count)
            / denominator
        ),
    )

@dataclass(frozen=True)
class Generation2CYearlyConcurrencySummary:
    exposure_minute_count: int

    mean_active_trade_count: Decimal
    maximum_active_trade_count: int

    mean_active_strategy_count: Decimal
    maximum_active_strategy_count: int

    mean_summed_position_multiplier: Decimal
    p95_summed_position_multiplier: Decimal
    p99_summed_position_multiplier: Decimal
    maximum_summed_position_multiplier: Decimal

    maximum_simultaneous_full_atr_risk_fraction: Decimal

    def __post_init__(self) -> None:
        if (
            isinstance(self.exposure_minute_count, bool)
            or not isinstance(self.exposure_minute_count, int)
            or self.exposure_minute_count <= 0
        ):
            raise ValueError(
                "exposure_minute_count must be positive integer"
            )

        for name in (
            "mean_active_trade_count",
            "mean_active_strategy_count",
            "mean_summed_position_multiplier",
            "p95_summed_position_multiplier",
            "p99_summed_position_multiplier",
            "maximum_summed_position_multiplier",
            "maximum_simultaneous_full_atr_risk_fraction",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")

            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

        for name in (
            "maximum_active_trade_count",
            "maximum_active_strategy_count",
        ):
            value = getattr(self, name)

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):
                raise ValueError(
                    f"{name} must be positive integer"
                )


def summarize_generation2c_yearly_concurrency(
    exposure: dict[datetime, ExposureMinuteResult],
) -> dict[int, Generation2CYearlyConcurrencySummary]:
    if not isinstance(exposure, dict):
        raise TypeError("exposure must be dict")

    if not exposure:
        return {}

    by_year: dict[
        int,
        list[ExposureMinuteResult],
    ] = {}

    for timestamp, result in exposure.items():
        if not isinstance(timestamp, datetime):
            raise TypeError(
                "exposure timestamp must be datetime"
            )

        if not isinstance(result, ExposureMinuteResult):
            raise TypeError(
                "exposure value must be ExposureMinuteResult"
            )

        by_year.setdefault(
            timestamp.year,
            [],
        ).append(result)

    summaries: dict[
        int,
        Generation2CYearlyConcurrencySummary,
    ] = {}

    for year in sorted(by_year):
        rows = tuple(by_year[year])

        trade_counts = tuple(
            Decimal(row.active_trade_count)
            for row in rows
        )

        strategy_counts = tuple(
            Decimal(row.active_strategy_count)
            for row in rows
        )

        summed_multipliers = tuple(
            row.summed_position_multiplier
            for row in rows
        )

        risk_fractions = tuple(
            Decimal(row.active_trade_count)
            * GENERATION2C_TARGET_RISK_FRACTION
            for row in rows
        )

        summaries[year] = (
            Generation2CYearlyConcurrencySummary(
                exposure_minute_count=len(rows),
                mean_active_trade_count=(
                    sum(trade_counts, Decimal(0))
                    / Decimal(len(trade_counts))
                ),
                maximum_active_trade_count=max(
                    row.active_trade_count
                    for row in rows
                ),
                mean_active_strategy_count=(
                    sum(strategy_counts, Decimal(0))
                    / Decimal(len(strategy_counts))
                ),
                maximum_active_strategy_count=max(
                    row.active_strategy_count
                    for row in rows
                ),
                mean_summed_position_multiplier=(
                    sum(summed_multipliers, Decimal(0))
                    / Decimal(len(summed_multipliers))
                ),
                p95_summed_position_multiplier=(
                    compute_generation2c_quantile(
                        summed_multipliers,
                        Decimal("0.95"),
                    )
                ),
                p99_summed_position_multiplier=(
                    compute_generation2c_quantile(
                        summed_multipliers,
                        Decimal("0.99"),
                    )
                ),
                maximum_summed_position_multiplier=max(
                    summed_multipliers
                ),
                maximum_simultaneous_full_atr_risk_fraction=max(
                    risk_fractions
                ),
            )
        )

    return summaries

@dataclass(frozen=True)
class Generation2CStrategyExposureSummary:
    strategy_hypothesis_id: str
    trade_count: int
    exposed_minute_count: int
    family_exposure_minute_share: Decimal
    maximum_concurrent_trade_count: int
    maximum_summed_position_multiplier: Decimal
    mean_active_position_multiplier: Decimal
    median_active_position_multiplier: Decimal

    def __post_init__(self) -> None:
        if self.strategy_hypothesis_id not in GENERATION2C_STRATEGY_IDS:
            raise ValueError(
                "unknown Generation-2C strategy id"
            )

        for name in (
            "trade_count",
            "exposed_minute_count",
            "maximum_concurrent_trade_count",
        ):
            value = getattr(self, name)

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):
                raise ValueError(
                    f"{name} must be positive integer"
                )

        for name in (
            "family_exposure_minute_share",
            "maximum_summed_position_multiplier",
            "mean_active_position_multiplier",
            "median_active_position_multiplier",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{name} must be Decimal"
                )

            if not value.is_finite():
                raise ValueError(
                    f"{name} must be finite"
                )

        if (
            self.family_exposure_minute_share
            <= Decimal(0)
            or self.family_exposure_minute_share
            > Decimal(1)
        ):
            raise ValueError(
                "family exposure minute share must be "
                "in (0, 1]"
            )

        for name in (
            "maximum_summed_position_multiplier",
            "mean_active_position_multiplier",
            "median_active_position_multiplier",
        ):
            if getattr(self, name) <= Decimal(0):
                raise ValueError(
                    f"{name} must be positive"
                )


def summarize_generation2c_strategy_exposure(
    trades: tuple[ExposureTrade, ...],
    *,
    family_exposure_minute_count: int,
) -> Generation2CStrategyExposureSummary:
    if not isinstance(trades, tuple):
        raise TypeError(
            "strategy trades must be tuple"
        )

    if not trades:
        raise ValueError(
            "strategy trades must not be empty"
        )

    if (
        isinstance(family_exposure_minute_count, bool)
        or not isinstance(family_exposure_minute_count, int)
        or family_exposure_minute_count <= 0
    ):
        raise ValueError(
            "family exposure minute count must be positive"
        )

    for trade in trades:
        if not isinstance(trade, ExposureTrade):
            raise TypeError(
                "strategy trade must be ExposureTrade"
            )

    strategy_ids = {
        trade.strategy_id
        for trade in trades
    }

    if len(strategy_ids) != 1:
        raise ValueError(
            "strategy trades must contain a "
            "single Generation-2C strategy"
        )

    strategy_id = next(iter(strategy_ids))

    exposure = aggregate_concurrent_exposure(trades)

    exposed_minute_count = len(exposure)

    if exposed_minute_count > family_exposure_minute_count:
        raise ValueError(
            "family exposure minute count must not be "
            "below strategy exposure minute count"
        )

    ordered = tuple(
        exposure[minute]
        for minute in sorted(exposure)
    )

    active_multipliers = tuple(
        item.summed_position_multiplier
        for item in ordered
    )

    return Generation2CStrategyExposureSummary(
        strategy_hypothesis_id=strategy_id,
        trade_count=len(trades),
        exposed_minute_count=exposed_minute_count,
        family_exposure_minute_share=(
            Decimal(exposed_minute_count)
            / Decimal(family_exposure_minute_count)
        ),
        maximum_concurrent_trade_count=max(
            item.active_trade_count
            for item in ordered
        ),
        maximum_summed_position_multiplier=max(
            active_multipliers
        ),
        mean_active_position_multiplier=(
            sum(
                active_multipliers,
                Decimal(0),
            )
            / Decimal(len(active_multipliers))
        ),
        median_active_position_multiplier=(
            compute_generation2c_quantile(
                active_multipliers,
                Decimal("0.5"),
            )
        ),
    )

@dataclass(frozen=True)
class Generation2CPairwiseOverlapResult:
    signal_jaccard: Decimal
    entry_jaccard: Decimal
    exposure_minute_jaccard: Decimal
    exposure_intersection_over_smaller: Decimal

    def __post_init__(self) -> None:
        for name in (
            "signal_jaccard",
            "entry_jaccard",
            "exposure_minute_jaccard",
            "exposure_intersection_over_smaller",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(
                    f"{name} must be Decimal"
                )

            if not value.is_finite():
                raise ValueError(
                    f"{name} must be finite"
                )

            if value < Decimal(0) or value > Decimal(1):
                raise ValueError(
                    f"{name} must be between zero and one"
                )


def _generation2c_jaccard(
    left: set[datetime],
    right: set[datetime],
) -> Decimal:
    union = left | right

    if not union:
        return Decimal(0)

    return (
        Decimal(len(left & right))
        / Decimal(len(union))
    )


def _generation2c_pairwise_exposure_minutes(
    trades: tuple[ExposureTrade, ...],
) -> set[datetime]:
    return build_exposure_minutes(trades)


def evaluate_generation2c_pairwise_overlap(
    *,
    left: tuple[ExposureTrade, ...],
    right: tuple[ExposureTrade, ...],
) -> Generation2CPairwiseOverlapResult:
    if not isinstance(left, tuple):
        raise TypeError("left must be tuple")

    if not isinstance(right, tuple):
        raise TypeError("right must be tuple")

    for trade in left + right:
        if not isinstance(trade, ExposureTrade):
            raise TypeError(
                "pairwise overlap requires ExposureTrade"
            )

        if trade.signal_timestamp is None:
            raise ValueError(
                "pairwise overlap requires signal timestamp"
            )

    left_signals = {
        trade.signal_timestamp
        for trade in left
    }

    right_signals = {
        trade.signal_timestamp
        for trade in right
    }

    left_entries = {
        trade.entry_timestamp
        for trade in left
    }

    right_entries = {
        trade.entry_timestamp
        for trade in right
    }

    left_exposure = (
        _generation2c_pairwise_exposure_minutes(
            left
        )
    )

    right_exposure = (
        _generation2c_pairwise_exposure_minutes(
            right
        )
    )

    exposure_intersection = len(
        left_exposure & right_exposure
    )

    smaller_exposure = min(
        len(left_exposure),
        len(right_exposure),
    )

    return Generation2CPairwiseOverlapResult(
        signal_jaccard=_generation2c_jaccard(
            left_signals,
            right_signals,
        ),
        entry_jaccard=_generation2c_jaccard(
            left_entries,
            right_entries,
        ),
        exposure_minute_jaccard=(
            _generation2c_jaccard(
                left_exposure,
                right_exposure,
            )
        ),
        exposure_intersection_over_smaller=(
            Decimal(exposure_intersection)
            / Decimal(smaller_exposure)
            if smaller_exposure
            else Decimal(0)
        ),
    )

@dataclass(frozen=True)
class Generation2CStrategyTailContribution:
    strategy_id: str
    p95_contribution_count: int
    p95_contribution_share: Decimal
    p99_contribution_count: int
    p99_contribution_share: Decimal

    def __post_init__(self) -> None:
        if not isinstance(self.strategy_id, str):
            raise TypeError("strategy_id must be str")

        if not self.strategy_id:
            raise ValueError("strategy_id must not be empty")

        for name in (
            "p95_contribution_count",
            "p99_contribution_count",
        ):
            value = getattr(self, name)

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value < 0
            ):
                raise ValueError(
                    f"{name} must be non-negative integer"
                )

        for name in (
            "p95_contribution_share",
            "p99_contribution_share",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")

            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

            if value < Decimal(0):
                raise ValueError(f"{name} must be non-negative")


@dataclass(frozen=True)
class Generation2CStrategyTailConcentrationResult:
    p95_threshold: Decimal
    p99_threshold: Decimal
    p95_exposure_minute_count: int
    p99_exposure_minute_count: int
    strategy_contributions: tuple[
        Generation2CStrategyTailContribution,
        ...,
    ]

    def __post_init__(self) -> None:
        for name in (
            "p95_threshold",
            "p99_threshold",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")

            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

        for name in (
            "p95_exposure_minute_count",
            "p99_exposure_minute_count",
        ):
            value = getattr(self, name)

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):
                raise ValueError(
                    f"{name} must be positive integer"
                )

        if not isinstance(self.strategy_contributions, tuple):
            raise TypeError(
                "strategy_contributions must be tuple"
            )

        observed = tuple(
            item.strategy_id
            for item in self.strategy_contributions
        )

        if observed != tuple(sorted(observed)):
            raise ValueError(
                "strategy contributions must use canonical ordering"
            )

        if len(observed) != len(set(observed)):
            raise ValueError(
                "strategy contributions must be unique"
            )


def compute_generation2c_strategy_tail_concentration(
    exposure: dict[datetime, ExposureMinuteResult],
    *,
    strategy_ids: tuple[str, ...],
) -> Generation2CStrategyTailConcentrationResult:
    if not isinstance(exposure, dict):
        raise TypeError("exposure must be dict")

    if not exposure:
        raise ValueError(
            "family exposure must not be empty"
        )

    if not isinstance(strategy_ids, tuple):
        raise TypeError("strategy_ids must be tuple")

    if not strategy_ids:
        raise ValueError(
            "strategy_ids must not be empty"
        )

    if any(
        not isinstance(strategy_id, str)
        for strategy_id in strategy_ids
    ):
        raise TypeError(
            "strategy_ids must contain str"
        )

    canonical_strategy_ids = tuple(
        sorted(set(strategy_ids))
    )

    if len(canonical_strategy_ids) != len(strategy_ids):
        raise ValueError(
            "strategy_ids must be unique"
        )

    ordered = tuple(
        (
            timestamp,
            exposure[timestamp],
        )
        for timestamp in sorted(exposure)
    )

    for timestamp, result in ordered:
        if not isinstance(timestamp, datetime):
            raise TypeError(
                "exposure timestamp must be datetime"
            )

        if not isinstance(result, ExposureMinuteResult):
            raise TypeError(
                "exposure value must be ExposureMinuteResult"
            )

    summed_multipliers = tuple(
        result.summed_position_multiplier
        for _, result in ordered
    )

    p95_threshold = compute_generation2c_quantile(
        summed_multipliers,
        Decimal("0.95"),
    )

    p99_threshold = compute_generation2c_quantile(
        summed_multipliers,
        Decimal("0.99"),
    )

    p95_rows = tuple(
        result
        for _, result in ordered
        if (
            result.summed_position_multiplier
            >= p95_threshold
        )
    )

    p99_rows = tuple(
        result
        for _, result in ordered
        if (
            result.summed_position_multiplier
            >= p99_threshold
        )
    )

    if not p95_rows:
        raise ValueError(
            "canonical p95 tail must not be empty"
        )

    if not p99_rows:
        raise ValueError(
            "canonical p99 tail must not be empty"
        )

    p95_denominator = Decimal(len(p95_rows))
    p99_denominator = Decimal(len(p99_rows))

    contributions = []

    for strategy_id in canonical_strategy_ids:
        p95_count = sum(
            strategy_id in result.active_strategy_ids
            for result in p95_rows
        )

        p99_count = sum(
            strategy_id in result.active_strategy_ids
            for result in p99_rows
        )

        contributions.append(
            Generation2CStrategyTailContribution(
                strategy_id=strategy_id,
                p95_contribution_count=p95_count,
                p95_contribution_share=(
                    Decimal(p95_count)
                    / p95_denominator
                ),
                p99_contribution_count=p99_count,
                p99_contribution_share=(
                    Decimal(p99_count)
                    / p99_denominator
                ),
            )
        )

    return Generation2CStrategyTailConcentrationResult(
        p95_threshold=p95_threshold,
        p99_threshold=p99_threshold,
        p95_exposure_minute_count=len(p95_rows),
        p99_exposure_minute_count=len(p99_rows),
        strategy_contributions=tuple(contributions),
    )

@dataclass(frozen=True)
class Generation2CExposureEpisode:
    start_timestamp: datetime
    end_timestamp: datetime
    duration_minutes: int
    peak_active_trade_count: int
    peak_active_strategy_count: int
    peak_summed_position_multiplier: Decimal
    peak_simultaneous_full_atr_risk_fraction: Decimal
    participating_strategy_ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.start_timestamp, datetime):
            raise TypeError("start_timestamp must be datetime")

        if not isinstance(self.end_timestamp, datetime):
            raise TypeError("end_timestamp must be datetime")

        if self.start_timestamp > self.end_timestamp:
            raise ValueError(
                "episode start timestamp must not follow end timestamp"
            )

        if (
            isinstance(self.duration_minutes, bool)
            or not isinstance(self.duration_minutes, int)
            or self.duration_minutes <= 0
        ):
            raise ValueError(
                "duration_minutes must be positive integer"
            )

        expected_duration = int(
            (
                self.end_timestamp
                - self.start_timestamp
            ).total_seconds()
            // 60
        ) + 1

        if self.duration_minutes != expected_duration:
            raise ValueError(
                "episode duration does not match contiguous timestamps"
            )

        for name in (
            "peak_active_trade_count",
            "peak_active_strategy_count",
        ):
            value = getattr(self, name)

            if (
                isinstance(value, bool)
                or not isinstance(value, int)
                or value <= 0
            ):
                raise ValueError(
                    f"{name} must be positive integer"
                )

        for name in (
            "peak_summed_position_multiplier",
            "peak_simultaneous_full_atr_risk_fraction",
        ):
            value = getattr(self, name)

            if not isinstance(value, Decimal):
                raise TypeError(f"{name} must be Decimal")

            if not value.is_finite():
                raise ValueError(f"{name} must be finite")

            if value <= Decimal(0):
                raise ValueError(f"{name} must be positive")

        if not isinstance(
            self.participating_strategy_ids,
            tuple,
        ):
            raise TypeError(
                "participating_strategy_ids must be tuple"
            )

        if not self.participating_strategy_ids:
            raise ValueError(
                "episode requires participating strategy identities"
            )

        if any(
            not isinstance(strategy_id, str)
            for strategy_id in self.participating_strategy_ids
        ):
            raise TypeError(
                "participating_strategy_ids must contain str"
            )

        if self.participating_strategy_ids != tuple(
            sorted(self.participating_strategy_ids)
        ):
            raise ValueError(
                "participating_strategy_ids must use canonical ordering"
            )

        if len(self.participating_strategy_ids) != len(
            set(self.participating_strategy_ids)
        ):
            raise ValueError(
                "participating_strategy_ids must be unique"
            )


def build_generation2c_contiguous_exposure_episodes(
    exposure: dict[datetime, ExposureMinuteResult],
) -> tuple[Generation2CExposureEpisode, ...]:
    if not isinstance(exposure, dict):
        raise TypeError("exposure must be dict")

    if not exposure:
        return ()

    ordered: list[
        tuple[datetime, ExposureMinuteResult]
    ] = []

    for timestamp, result in exposure.items():
        if not isinstance(timestamp, datetime):
            raise TypeError(
                "exposure timestamp must be datetime"
            )

        if not isinstance(result, ExposureMinuteResult):
            raise TypeError(
                "exposure value must be ExposureMinuteResult"
            )

        if (
            result.active_strategy_count > 0
            and len(result.active_strategy_ids)
            != result.active_strategy_count
        ):
            raise ValueError(
                "strategy participation identity unavailable"
            )

        ordered.append((timestamp, result))

    ordered.sort(key=lambda item: item[0])

    episodes: list[Generation2CExposureEpisode] = []
    current: list[
        tuple[datetime, ExposureMinuteResult]
    ] = []

    def finalize(
        rows: list[
            tuple[datetime, ExposureMinuteResult]
        ],
    ) -> Generation2CExposureEpisode:
        start_timestamp = rows[0][0]
        end_timestamp = rows[-1][0]

        participating_strategy_ids = tuple(
            sorted(
                {
                    strategy_id
                    for _, result in rows
                    for strategy_id
                    in result.active_strategy_ids
                }
            )
        )

        return Generation2CExposureEpisode(
            start_timestamp=start_timestamp,
            end_timestamp=end_timestamp,
            duration_minutes=len(rows),
            peak_active_trade_count=max(
                result.active_trade_count
                for _, result in rows
            ),
            peak_active_strategy_count=max(
                result.active_strategy_count
                for _, result in rows
            ),
            peak_summed_position_multiplier=max(
                result.summed_position_multiplier
                for _, result in rows
            ),
            peak_simultaneous_full_atr_risk_fraction=max(
                Decimal(result.active_trade_count)
                * GENERATION2C_TARGET_RISK_FRACTION
                for _, result in rows
            ),
            participating_strategy_ids=(
                participating_strategy_ids
            ),
        )

    for timestamp, result in ordered:
        if not current:
            current.append((timestamp, result))
            continue

        previous_timestamp = current[-1][0]

        if (
            timestamp - previous_timestamp
            == timedelta(minutes=1)
        ):
            current.append((timestamp, result))
            continue

        episodes.append(finalize(current))
        current = [(timestamp, result)]

    episodes.append(finalize(current))

    return tuple(episodes)
