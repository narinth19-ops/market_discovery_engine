"""Pure Generation-2B ATR-risk-normalized sizing evaluator."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


ZERO = Decimal(0)
TARGET_RISK_FRACTION = Decimal("0.001")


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

    raw_path = (
        trade.gross_price_return
        * position_multiplier
    )

    normalized_path = (
        trade.gross_barrier_return
        * TARGET_RISK_FRACTION
    )

    if raw_path != normalized_path:
        raise ValueError(
            "raw and normalized sized-return paths do not reconcile"
        )

    return Generation2BSizedTrade(
        atr_fraction=atr_fraction,
        position_multiplier=position_multiplier,
        gross_sized_return=raw_path,
    )
