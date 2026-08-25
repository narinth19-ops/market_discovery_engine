"""Generation-2B corrected execution runner boundary."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    Generation2ALedgerRow,
)
from .generation2b_risk_normalized_reconciliation import (
    Generation2AReconciliationReference,
    Generation2BReconciliationResult,
    Generation2BReconciliationSubject,
    verify_generation2b_reconciliation,
)
from .generation2b_risk_normalized_robustness_projection import (
    project_generation2b_robustness,
)
from .generation2b_risk_normalized_sizing_batch_evaluator import (
    Generation2BSizingBatchResult,
    evaluate_generation2b_sizing_batch,
)


CORRECTED_EXECUTION_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc"
)

GENERATION2B_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS


@dataclass(frozen=True)
class Generation2BExecutionResult:
    execution_manifest_identity: str
    batch_result: Generation2BSizingBatchResult
    reconciliation_results: tuple[
        Generation2BReconciliationResult,
        ...,
    ] = ()


def _validate_reconciliation_family(
    references: Sequence[
        Generation2AReconciliationReference
    ],
) -> Mapping[str, Generation2AReconciliationReference]:
    if len(references) != len(GENERATION2B_STRATEGY_IDS):
        raise ValueError(
            "Generation-2B reconciliation requires complete frozen family"
        )

    observed_ids = tuple(
        reference.strategy_hypothesis_id
        for reference in references
    )

    if observed_ids != GENERATION2B_STRATEGY_IDS:
        raise ValueError(
            "Generation-2B reconciliation references must match "
            "exact frozen family and order"
        )

    return {
        reference.strategy_hypothesis_id: reference
        for reference in references
    }


def run_generation2b_execution(
    *,
    execution_manifest_identity: str,
    ledgers: Mapping[
        str,
        Sequence[Generation2ALedgerRow],
    ],
    g2a_references: Sequence[
        Generation2AReconciliationReference
    ] | None = None,
) -> Generation2BExecutionResult:
    if (
        execution_manifest_identity
        != CORRECTED_EXECUTION_MANIFEST_IDENTITY
    ):
        raise ValueError(
            "generation2b corrected execution manifest identity mismatch"
        )

    batch_result = evaluate_generation2b_sizing_batch(
        ledgers
    )

    if g2a_references is None:
        return Generation2BExecutionResult(
            execution_manifest_identity=(
                execution_manifest_identity
            ),
            batch_result=batch_result,
        )

    references_by_id = _validate_reconciliation_family(
        g2a_references
    )

    reconciliation_results = []

    for strategy_id in GENERATION2B_STRATEGY_IDS:
        projection = project_generation2b_robustness(
            strategy_hypothesis_id=strategy_id,
            rows=ledgers[strategy_id],
        )

        subject = Generation2BReconciliationSubject(
            strategy_hypothesis_id=(
                projection.strategy_hypothesis_id
            ),
            classification=projection.classification,
            gross_sized_cumulative=(
                projection.gross_sized_cumulative
            ),
            gross_sized_mean=projection.gross_sized_mean,
            early=projection.early,
            middle=projection.middle,
            late=projection.late,
            second_half=projection.second_half,
            positive_year_count=(
                projection.positive_year_count
            ),
            negative_year_count=(
                projection.negative_year_count
            ),
            active_year_count=(
                projection.active_year_count
            ),
            nonpositive_rolling_window_count=(
                projection.nonpositive_rolling_window_count
            ),
            rolling_window_count=(
                projection.rolling_window_count
            ),
            top_one_percent_count=(
                projection.top_one_percent_count
            ),
            top_one_percent_contribution=(
                projection.top_one_percent_contribution
            ),
            cumulative_excluding_top_one_percent=(
                projection
                .cumulative_excluding_top_one_percent
            ),
        )

        reconciliation_results.append(
            verify_generation2b_reconciliation(
                references_by_id[strategy_id],
                subject,
            )
        )

    return Generation2BExecutionResult(
        execution_manifest_identity=(
            execution_manifest_identity
        ),
        batch_result=batch_result,
        reconciliation_results=tuple(
            reconciliation_results
        ),
    )
