"""Pure Generation-2B corrected execution result materializer."""

from __future__ import annotations

from decimal import Decimal
from typing import Sequence

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)
from .generation2b_execution_result import (
    Generation2BExecutionArtifactResult,
    Generation2BExecutionReconciliationResult,
    Generation2BExecutionStrategyResult,
    compute_generation2b_execution_result_identity,
)
from .generation2b_execution_runner import (
    Generation2BExecutionResult,
)


GENERATION2B_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS


def _require_sha256(
    value: str,
    name: str,
) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str")

    if (
        not value.startswith("sha256:")
        or len(value) != 71
        or any(
            char not in "0123456789abcdef"
            for char in value[7:]
        )
    ):
        raise ValueError(
            f"{name} must be sha256 identity"
        )

    return value


def _decimal_string(value: Decimal, name: str) -> str:
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal")

    if not value.is_finite():
        raise ValueError(f"{name} must be finite")

    return str(value)


def _validate_ledger_identities(
    ledger_identities: Sequence[
        tuple[str, str]
    ],
) -> tuple[tuple[str, str], ...]:
    if not isinstance(ledger_identities, tuple):
        raise TypeError(
            "ledger_identities must be tuple"
        )

    observed_ids = tuple(
        item[0]
        for item in ledger_identities
    )

    if observed_ids != GENERATION2B_STRATEGY_IDS:
        raise ValueError(
            "ledger identities must match exact "
            "Generation-2B family and order"
        )

    for item in ledger_identities:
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

    return tuple(ledger_identities)


def materialize_generation2b_execution_result(
    *,
    execution_result: Generation2BExecutionResult,
    phase2b_batch_result_identity: str,
    ledger_identities: tuple[
        tuple[str, str],
        ...,
    ],
) -> Generation2BExecutionArtifactResult:
    if not isinstance(
        execution_result,
        Generation2BExecutionResult,
    ):
        raise TypeError(
            "execution_result must be "
            "Generation2BExecutionResult"
        )

    _require_sha256(
        phase2b_batch_result_identity,
        "phase2b_batch_result_identity",
    )

    validated_ledger_identities = (
        _validate_ledger_identities(
            ledger_identities
        )
    )

    batch_result = execution_result.batch_result

    strategy_results = tuple(
        Generation2BExecutionStrategyResult(
            strategy_hypothesis_id=(
                result.strategy_hypothesis_id
            ),
            trade_count=result.trade_count,
            minimum_position_multiplier=(
                _decimal_string(
                    result.minimum_position_multiplier,
                    "minimum_position_multiplier",
                )
            ),
            maximum_position_multiplier=(
                _decimal_string(
                    result.maximum_position_multiplier,
                    "maximum_position_multiplier",
                )
            ),
            mean_position_multiplier=(
                _decimal_string(
                    result.mean_position_multiplier,
                    "mean_position_multiplier",
                )
            ),
            median_position_multiplier=(
                _decimal_string(
                    result.median_position_multiplier,
                    "median_position_multiplier",
                )
            ),
            minimum_atr_fraction=(
                _decimal_string(
                    result.minimum_atr_fraction,
                    "minimum_atr_fraction",
                )
            ),
            maximum_atr_fraction=(
                _decimal_string(
                    result.maximum_atr_fraction,
                    "maximum_atr_fraction",
                )
            ),
            mean_atr_fraction=(
                _decimal_string(
                    result.mean_atr_fraction,
                    "mean_atr_fraction",
                )
            ),
            median_atr_fraction=(
                _decimal_string(
                    result.median_atr_fraction,
                    "median_atr_fraction",
                )
            ),
            normalized_cumulative=(
                _decimal_string(
                    result.normalized_cumulative,
                    "normalized_cumulative",
                )
            ),
            normalized_mean=(
                _decimal_string(
                    result.normalized_mean,
                    "normalized_mean",
                )
            ),
            gross_sized_cumulative=(
                _decimal_string(
                    result.gross_sized_cumulative,
                    "gross_sized_cumulative",
                )
            ),
            gross_sized_mean=(
                _decimal_string(
                    result.gross_sized_mean,
                    "gross_sized_mean",
                )
            ),
        )
        for result in batch_result.results
    )

    reconciliation_results = tuple(
        Generation2BExecutionReconciliationResult(
            strategy_hypothesis_id=(
                result.strategy_hypothesis_id
            ),
            classification=result.classification,
            reconciled=result.reconciled,
        )
        for result in execution_result.reconciliation_results
    )

    return Generation2BExecutionArtifactResult(
        result_version=1,
        execution_manifest_identity=(
            execution_result.execution_manifest_identity
        ),
        phase2b_batch_result_identity=(
            phase2b_batch_result_identity
        ),
        ledger_identities=(
            validated_ledger_identities
        ),
        target_risk_fraction=(
            _decimal_string(
                batch_result.target_risk_fraction,
                "target_risk_fraction",
            )
        ),
        strategy_results=strategy_results,
        reconciliation_results=(
            reconciliation_results
        ),
    )
