from __future__ import annotations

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

    def __post_init__(self) -> None:
        if self.strategy_id not in GENERATION2C_STRATEGY_IDS:
            raise ValueError(
                "unknown Generation-2C strategy id"
            )

        if self.entry_timestamp > self.exit_timestamp:
            raise ValueError("entry timestamp must not follow exit")

        if not self.position_multiplier.is_finite():
            raise ValueError("position multiplier must be finite")


@dataclass(frozen=True)
class ExposureMinuteResult:
    active_trade_count: int
    active_strategy_count: int
    summed_position_multiplier: Decimal
    maximum_position_multiplier: Decimal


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

    minutes = build_exposure_minutes(trades)

    for minute in sorted(minutes):
        active = tuple(
            trade
            for trade in trades
            if trade.entry_timestamp <= minute <= trade.exit_timestamp
        )

        strategy_ids = {
            trade.strategy_id
            for trade in active
        }

        multipliers = tuple(
            trade.position_multiplier
            for trade in active
        )

        exposure[minute] = ExposureMinuteResult(
            active_trade_count=len(active),
            active_strategy_count=len(strategy_ids),
            summed_position_multiplier=sum(
                multipliers,
                Decimal(0),
            ),
            maximum_position_multiplier=max(
                multipliers,
                default=Decimal(0),
            ),
        )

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
