"""Pure Generation-2B ATR-risk-normalized sizing evaluator."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

ZERO = Decimal(0)
TARGET_RISK_FRACTION = Decimal("0.001")

_BINARY64_UNIT_ROUNDOFF = Decimal(2) ** Decimal(-53)

GENERATION2B_BINARY64_RECONCILIATION_BOUND = (
    Decimal(6) * _BINARY64_UNIT_ROUNDOFF
    / (
        Decimal(1)
        - Decimal(6) * _BINARY64_UNIT_ROUNDOFF
    )
)


def _require_finite(
    value: Decimal,
    name: str,
) -> Decimal:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite")

    return value


def _require_positive(
    value: Decimal,
    name: str,
) -> Decimal:
    _require_finite(value, name)

    if value <= ZERO:
        raise ValueError(f"{name} must be positive")

    return value


@dataclass(frozen=True)
class Generation2BSizingTrade:
    entry_price: Decimal
    atr_at_signal: Decimal
    gross_price_return: Decimal
    gross_barrier_return: Decimal

    def __post_init__(self) -> None:
        _require_positive(
            self.entry_price,
            "entry_price",
        )
        _require_positive(
            self.atr_at_signal,
            "atr_at_signal",
        )
        _require_finite(
            self.gross_price_return,
            "gross_price_return",
        )
        _require_finite(
            self.gross_barrier_return,
            "gross_barrier_return",
        )


@dataclass(frozen=True)
class Generation2BSizedTrade:
    atr_fraction: Decimal
    position_multiplier: Decimal
    gross_sized_return: Decimal
    reconciliation_relative_residual: Decimal
    reconciliation_passed: bool

    def __post_init__(self) -> None:
        _require_positive(
            self.atr_fraction,
            "atr_fraction",
        )
        _require_positive(
            self.position_multiplier,
            "position_multiplier",
        )
        _require_finite(
            self.gross_sized_return,
            "gross_sized_return",
        )
        _require_finite(
            self.reconciliation_relative_residual,
            "reconciliation_relative_residual",
        )

        if self.reconciliation_relative_residual < ZERO:
            raise ValueError(
                "reconciliation_relative_residual "
                "must be non-negative"
            )

        if not isinstance(self.reconciliation_passed, bool):
            raise TypeError(
                "reconciliation_passed must be bool"
            )


def _binary64_sized_paths(
    trade: Generation2BSizingTrade,
) -> tuple[float, float]:
    entry = float(trade.entry_price)
    atr = float(trade.atr_at_signal)
    gross = float(trade.gross_price_return)
    barrier = float(trade.gross_barrier_return)

    atr_fraction = atr / entry
    position_multiplier = (
        float(TARGET_RISK_FRACTION)
        / atr_fraction
    )

    raw_sized = (
        gross
        * position_multiplier
    )

    normalized_sized = (
        barrier
        * float(TARGET_RISK_FRACTION)
    )

    return raw_sized, normalized_sized


def _verify_binary64_reconciliation(
    trade: Generation2BSizingTrade,
) -> Decimal:
    raw_sized, normalized_sized = (
        _binary64_sized_paths(trade)
    )

    raw_decimal = Decimal.from_float(raw_sized)
    normalized_decimal = Decimal.from_float(
        normalized_sized
    )

    if raw_decimal == ZERO or normalized_decimal == ZERO:
        if raw_decimal == ZERO and normalized_decimal == ZERO:
            return ZERO

        raise ValueError(
            "generation2b numerical reconciliation failed"
        )

    if (
        raw_decimal.is_signed()
        != normalized_decimal.is_signed()
    ):
        raise ValueError(
            "generation2b numerical reconciliation failed"
        )

    residual = abs(
        raw_decimal
        / normalized_decimal
        - Decimal(1)
    )

    if (
        residual
        > GENERATION2B_BINARY64_RECONCILIATION_BOUND
    ):
        raise ValueError(
            "generation2b numerical reconciliation failed"
        )

    return residual


def evaluate_generation2b_sizing_trade(
    trade: Generation2BSizingTrade,
) -> Generation2BSizedTrade:
    atr_fraction = (
        trade.atr_at_signal
        / trade.entry_price
    )

    position_multiplier = (
        TARGET_RISK_FRACTION
        / atr_fraction
    )

    #
    # Authoritative Generation-2B economic representation.
    #
    gross_sized_return = (
        trade.gross_barrier_return
        * TARGET_RISK_FRACTION
    )

    #
    # Binary64 raw-price path is diagnostic only.
    #
    reconciliation_relative_residual = (
        _verify_binary64_reconciliation(trade)
    )

    return Generation2BSizedTrade(
        atr_fraction=atr_fraction,
        position_multiplier=position_multiplier,
        gross_sized_return=gross_sized_return,
        reconciliation_relative_residual=(
            reconciliation_relative_residual
        ),
        reconciliation_passed=True,
    )
