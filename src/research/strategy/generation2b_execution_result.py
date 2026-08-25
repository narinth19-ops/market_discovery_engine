"""Immutable Generation-2B corrected execution result identity boundary."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import json

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)


GENERATION2B_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS
TARGET_RISK_FRACTION = "0.001"
_ALLOWED_CLASSIFICATIONS = frozenset(
    {"N1", "N2", "N3", "N4", "N5"}
)


def _require_sha256(
    value: str,
    name: str,
) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str")

    if (
        not value.startswith("sha256:")
        or len(value) != 71
    ):
        raise ValueError(f"{name} must be sha256 identity")

    digest = value[7:]

    if any(
        char not in "0123456789abcdef"
        for char in digest
    ):
        raise ValueError(f"{name} must be sha256 identity")

    return value


def _require_decimal_string(
    value: str,
    name: str,
) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be decimal string")

    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError):
        raise ValueError(
            f"{name} must be finite decimal string"
        ) from None

    if not parsed.is_finite():
        raise ValueError(
            f"{name} must be finite decimal string"
        )

    return value


def _require_positive_int(
    value: int,
    name: str,
) -> int:
    if (
        not isinstance(value, int)
        or isinstance(value, bool)
        or value <= 0
    ):
        raise ValueError(f"{name} must be positive integer")

    return value


@dataclass(frozen=True)
class Generation2BExecutionStrategyResult:
    strategy_hypothesis_id: str
    trade_count: int

    minimum_position_multiplier: str
    maximum_position_multiplier: str
    mean_position_multiplier: str
    median_position_multiplier: str

    minimum_atr_fraction: str
    maximum_atr_fraction: str
    mean_atr_fraction: str
    median_atr_fraction: str

    normalized_cumulative: str
    normalized_mean: str

    gross_sized_cumulative: str
    gross_sized_mean: str

    def __post_init__(self) -> None:
        if (
            self.strategy_hypothesis_id
            not in GENERATION2B_STRATEGY_IDS
        ):
            raise ValueError(
                "unknown Generation-2B strategy id"
            )

        _require_positive_int(
            self.trade_count,
            "trade_count",
        )

        decimal_fields = (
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
        )

        for name in decimal_fields:
            _require_decimal_string(
                getattr(self, name),
                name,
            )


@dataclass(frozen=True)
class Generation2BExecutionReconciliationResult:
    strategy_hypothesis_id: str
    classification: str
    reconciled: bool

    def __post_init__(self) -> None:
        if (
            self.strategy_hypothesis_id
            not in GENERATION2B_STRATEGY_IDS
        ):
            raise ValueError(
                "unknown Generation-2B strategy id"
            )

        if self.classification not in _ALLOWED_CLASSIFICATIONS:
            raise ValueError(
                "classification must be one of N1/N2/N3/N4/N5"
            )

        if not isinstance(self.reconciled, bool):
            raise TypeError("reconciled must be bool")


@dataclass(frozen=True)
class Generation2BExecutionArtifactResult:
    result_version: int

    execution_manifest_identity: str
    phase2b_batch_result_identity: str

    ledger_identities: tuple[
        tuple[str, str],
        ...,
    ]

    target_risk_fraction: str

    strategy_results: tuple[
        Generation2BExecutionStrategyResult,
        ...,
    ]

    reconciliation_results: tuple[
        Generation2BExecutionReconciliationResult,
        ...,
    ]

    def __post_init__(self) -> None:
        if self.result_version != 1:
            raise ValueError("result_version must be 1")

        _require_sha256(
            self.execution_manifest_identity,
            "execution_manifest_identity",
        )
        _require_sha256(
            self.phase2b_batch_result_identity,
            "phase2b_batch_result_identity",
        )

        if not isinstance(self.ledger_identities, tuple):
            raise TypeError(
                "ledger_identities must be tuple"
            )

        observed_ledger_ids = tuple(
            item[0]
            for item in self.ledger_identities
        )

        if observed_ledger_ids != GENERATION2B_STRATEGY_IDS:
            raise ValueError(
                "ledger identities must match exact "
                "Generation-2B family and order"
            )

        for item in self.ledger_identities:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
            ):
                raise ValueError(
                    "ledger identity entry must be "
                    "(strategy_id, sha256)"
                )

            strategy_id, identity = item

            if strategy_id not in GENERATION2B_STRATEGY_IDS:
                raise ValueError(
                    "unknown Generation-2B strategy id"
                )

            _require_sha256(
                identity,
                f"{strategy_id} ledger identity",
            )

        if self.target_risk_fraction != TARGET_RISK_FRACTION:
            raise ValueError(
                "target_risk_fraction must be 0.001"
            )

        strategy_ids = tuple(
            result.strategy_hypothesis_id
            for result in self.strategy_results
        )

        if strategy_ids != GENERATION2B_STRATEGY_IDS:
            raise ValueError(
                "strategy results must match exact "
                "Generation-2B family"
            )

        reconciliation_ids = tuple(
            result.strategy_hypothesis_id
            for result in self.reconciliation_results
        )

        if reconciliation_ids != GENERATION2B_STRATEGY_IDS:
            raise ValueError(
                "reconciliation results must match exact "
                "Generation-2B family"
            )

        if not all(
            result.reconciled
            for result in self.reconciliation_results
        ):
            raise ValueError(
                "all Generation-2B reconciliation results "
                "must pass"
            )


def _strategy_preimage(
    result: Generation2BExecutionStrategyResult,
) -> dict[str, object]:
    return {
        "strategy_hypothesis_id": (
            result.strategy_hypothesis_id
        ),
        "trade_count": result.trade_count,
        "minimum_position_multiplier": (
            result.minimum_position_multiplier
        ),
        "maximum_position_multiplier": (
            result.maximum_position_multiplier
        ),
        "mean_position_multiplier": (
            result.mean_position_multiplier
        ),
        "median_position_multiplier": (
            result.median_position_multiplier
        ),
        "minimum_atr_fraction": (
            result.minimum_atr_fraction
        ),
        "maximum_atr_fraction": (
            result.maximum_atr_fraction
        ),
        "mean_atr_fraction": (
            result.mean_atr_fraction
        ),
        "median_atr_fraction": (
            result.median_atr_fraction
        ),
        "normalized_cumulative": (
            result.normalized_cumulative
        ),
        "normalized_mean": result.normalized_mean,
        "gross_sized_cumulative": (
            result.gross_sized_cumulative
        ),
        "gross_sized_mean": (
            result.gross_sized_mean
        ),
    }


def _reconciliation_preimage(
    result: Generation2BExecutionReconciliationResult,
) -> dict[str, object]:
    return {
        "strategy_hypothesis_id": (
            result.strategy_hypothesis_id
        ),
        "classification": result.classification,
        "reconciled": result.reconciled,
    }


def compute_generation2b_execution_result_identity(
    result: Generation2BExecutionArtifactResult,
) -> str:
    if not isinstance(
        result,
        Generation2BExecutionArtifactResult,
    ):
        raise TypeError(
            "result must be Generation2BExecutionArtifactResult"
        )

    preimage = {
        "result_version": result.result_version,
        "execution_manifest_identity": (
            result.execution_manifest_identity
        ),
        "phase2b_batch_result_identity": (
            result.phase2b_batch_result_identity
        ),
        "ledger_identities": [
            {
                "strategy_hypothesis_id": strategy_id,
                "ledger_identity": identity,
            }
            for strategy_id, identity
            in result.ledger_identities
        ],
        "target_risk_fraction": (
            result.target_risk_fraction
        ),
        "strategy_results": [
            _strategy_preimage(item)
            for item in result.strategy_results
        ],
        "reconciliation_results": [
            _reconciliation_preimage(item)
            for item in result.reconciliation_results
        ],
    }

    payload = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return (
        "sha256:"
        + hashlib.sha256(payload).hexdigest()
    )
