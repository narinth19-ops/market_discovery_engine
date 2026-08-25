"""Generation-2B exact reconciliation against frozen Generation-2A evidence."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.research.strategy.generation2b_risk_normalized_sizing_evaluator import (
    TARGET_RISK_FRACTION,
)


ZERO = Decimal(0)
_ALLOWED_CLASSIFICATIONS = frozenset(
    {"N1", "N2", "N3", "N4", "N5"}
)


def _require_decimal(
    value: Decimal,
    name: str,
) -> Decimal:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite")

    return value


def _require_nonnegative_int(
    value: int,
    name: str,
) -> int:
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < 0
    ):
        raise ValueError(
            f"{name} must be a non-negative integer"
        )

    return value


def _require_strategy_id(value: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(
            "strategy_hypothesis_id must be non-empty"
        )

    return value


def _require_classification(value: str) -> str:
    if value not in _ALLOWED_CLASSIFICATIONS:
        raise ValueError(
            "classification must be one of N1/N2/N3/N4/N5"
        )

    return value


@dataclass(frozen=True)
class Generation2AReconciliationReference:
    strategy_hypothesis_id: str
    classification: str

    normalized_cumulative: Decimal
    normalized_mean: Decimal

    early: Decimal
    middle: Decimal
    late: Decimal
    second_half: Decimal

    positive_year_count: int
    negative_year_count: int
    active_year_count: int

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    top_one_percent_count: int
    top_one_percent_contribution: Decimal
    cumulative_excluding_top_one_percent: Decimal

    def __post_init__(self) -> None:
        _require_strategy_id(
            self.strategy_hypothesis_id
        )
        _require_classification(
            self.classification
        )

        for name in (
            "normalized_cumulative",
            "normalized_mean",
            "early",
            "middle",
            "late",
            "second_half",
            "top_one_percent_contribution",
            "cumulative_excluding_top_one_percent",
        ):
            _require_decimal(
                getattr(self, name),
                name,
            )

        for name in (
            "positive_year_count",
            "negative_year_count",
            "active_year_count",
            "nonpositive_rolling_window_count",
            "rolling_window_count",
            "top_one_percent_count",
        ):
            _require_nonnegative_int(
                getattr(self, name),
                name,
            )

        if (
            self.positive_year_count
            + self.negative_year_count
            > self.active_year_count
        ):
            raise ValueError(
                "positive and negative year counts exceed active years"
            )

        if (
            self.nonpositive_rolling_window_count
            > self.rolling_window_count
        ):
            raise ValueError(
                "nonpositive rolling windows exceed total windows"
            )


@dataclass(frozen=True)
class Generation2BReconciliationSubject:
    strategy_hypothesis_id: str
    classification: str

    gross_sized_cumulative: Decimal
    gross_sized_mean: Decimal

    early: Decimal
    middle: Decimal
    late: Decimal
    second_half: Decimal

    positive_year_count: int
    negative_year_count: int
    active_year_count: int

    nonpositive_rolling_window_count: int
    rolling_window_count: int

    top_one_percent_count: int
    top_one_percent_contribution: Decimal
    cumulative_excluding_top_one_percent: Decimal

    def __post_init__(self) -> None:
        _require_strategy_id(
            self.strategy_hypothesis_id
        )
        _require_classification(
            self.classification
        )

        for name in (
            "gross_sized_cumulative",
            "gross_sized_mean",
            "early",
            "middle",
            "late",
            "second_half",
            "top_one_percent_contribution",
            "cumulative_excluding_top_one_percent",
        ):
            _require_decimal(
                getattr(self, name),
                name,
            )

        for name in (
            "positive_year_count",
            "negative_year_count",
            "active_year_count",
            "nonpositive_rolling_window_count",
            "rolling_window_count",
            "top_one_percent_count",
        ):
            _require_nonnegative_int(
                getattr(self, name),
                name,
            )

        if (
            self.positive_year_count
            + self.negative_year_count
            > self.active_year_count
        ):
            raise ValueError(
                "positive and negative year counts exceed active years"
            )

        if (
            self.nonpositive_rolling_window_count
            > self.rolling_window_count
        ):
            raise ValueError(
                "nonpositive rolling windows exceed total windows"
            )


@dataclass(frozen=True)
class Generation2BReconciliationResult:
    strategy_hypothesis_id: str
    classification: str
    reconciled: bool

    def __post_init__(self) -> None:
        _require_strategy_id(
            self.strategy_hypothesis_id
        )
        _require_classification(
            self.classification
        )

        if not isinstance(self.reconciled, bool):
            raise TypeError(
                "reconciled must be bool"
            )


def _require_equal(
    observed: object,
    expected: object,
    name: str,
) -> None:
    if observed != expected:
        raise ValueError(
            f"Generation-2B reconciliation mismatch: {name}"
        )


def _require_scaled(
    observed: Decimal,
    upstream: Decimal,
    name: str,
) -> None:
    expected = (
        upstream
        * TARGET_RISK_FRACTION
    )

    if observed != expected:
        raise ValueError(
            f"Generation-2B scalar reconciliation mismatch: {name}"
        )


def verify_generation2b_reconciliation(
    reference: Generation2AReconciliationReference,
    subject: Generation2BReconciliationSubject,
) -> Generation2BReconciliationResult:
    _require_equal(
        subject.strategy_hypothesis_id,
        reference.strategy_hypothesis_id,
        "strategy_hypothesis_id",
    )

    _require_equal(
        subject.classification,
        reference.classification,
        "classification",
    )

    _require_scaled(
        subject.gross_sized_cumulative,
        reference.normalized_cumulative,
        "cumulative",
    )
    _require_scaled(
        subject.gross_sized_mean,
        reference.normalized_mean,
        "mean",
    )

    for name in (
        "early",
        "middle",
        "late",
        "second_half",
        "cumulative_excluding_top_one_percent",
    ):
        _require_scaled(
            getattr(subject, name),
            getattr(reference, name),
            name,
        )

    for name in (
        "positive_year_count",
        "negative_year_count",
        "active_year_count",
        "nonpositive_rolling_window_count",
        "rolling_window_count",
        "top_one_percent_count",
    ):
        _require_equal(
            getattr(subject, name),
            getattr(reference, name),
            name,
        )

    _require_equal(
        subject.top_one_percent_contribution,
        reference.top_one_percent_contribution,
        "top_one_percent_contribution",
    )

    return Generation2BReconciliationResult(
        strategy_hypothesis_id=(
            subject.strategy_hypothesis_id
        ),
        classification=subject.classification,
        reconciled=True,
    )
