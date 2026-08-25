"""Production invocation boundary for Generation-2B sizing replay."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Mapping

from .generation2b_trade_level_sizing_replay import (
    GENERATION2A_NORMALIZED_RESULT_IDENTITY,
    GENERATION2B_ARTIFACT_IDENTITY,
    GENERATION2B_ARTIFACT_SHA256,
    GENERATION2B_EXECUTION_MANIFEST_IDENTITY,
    GENERATION2B_PHASE2B_BATCH_RESULT_IDENTITY,
    GENERATION2B_REPLAY_LEDGER_IDENTITIES,
    GENERATION2B_REPLAY_SOURCE_ROW_COUNT,
    GENERATION2B_REPLAY_STRATEGY_IDS,
    GENERATION2B_REPLAY_TARGET_RISK_FRACTION,
    GENERATION2B_SEMANTIC_RESULT_IDENTITY,
    GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY,
    Generation2BTradeLevelSizingReplayReconciliation,
    Generation2BTradeLevelSizingSourceRow,
)
from .generation2b_trade_level_sizing_replay_execution_release import (
    GENERATION2B_REPLAY_DECIMAL_CONTEXT_AUTHORITY,
    GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY,
    GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS,
    GENERATION2B_REPLAY_SCIENTIFIC_CODE_COMMIT,
    Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
    Generation2BTradeLevelSizingReplayExecutionReleaseResult,
    execute_generation2b_trade_level_sizing_replay_release,
)


GENERATION2B_SIZING_REPLAY_INVOCATION_AUTHORITY_IDENTITY = (
    "sha256:42e5d8c82e6c76fffee38dfb632fef903"
    "caac05d6cd1005206cd33e6f1e3fada"
)
GENERATION2B_SIZING_REPLAY_SCIENTIFIC_COMMIT = (
    "f07f15abfe4c3fdd16134bbaeba893fca18cf5db"
)
GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_COMMIT = (
    "4ad32ae74be63b0b5c6bacd1f327a4da7f0e1a15"
)
GENERATION2B_SIZING_REPLAY_AUTHORITY_IDENTITY = (
    "sha256:0da17b25695ea103e578d2678762297d"
    "f9bc34a4c082ad7155490008da61ac6f"
)
GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY = (
    "sha256:5295da97f54d18f8d9fdc648d6bfcc57"
    "b6a6ddc0a207781617612b632a685e81"
)
GENERATION2B_SIZING_REPLAY_CANONICAL_OUTPUT_PATH = Path(
    "results/strategy_research/generation_2b/"
    "trade_level_sizing_replay.json"
)
GENERATION2B_SIZING_REPLAY_G2B_ARTIFACT_SHA256 = (
    "2b1fe1fa2fb312d3a1271fe7434935e8"
    "b829b723edd647ab0ebb24371daec31f"
)
GENERATION2B_SIZING_REPLAY_TARGET_RISK_FRACTION = "0.001"
GENERATION2B_SIZING_REPLAY_SOURCE_ROW_COUNT = 584_914
GENERATION2B_SIZING_REPLAY_STRATEGY_IDS = GENERATION2B_REPLAY_STRATEGY_IDS

GENERATION2B_SIZING_REPLAY_INVOCATION_FAILURE_CATEGORIES = (
    "CODE_AUTHORITY_FAILURE",
    "UPSTREAM_AUTHORITY_FAILURE",
    "LEDGER_IDENTITY_FAILURE",
    "ROW_COUNT_FAILURE",
    "DECIMAL_AUTHORITY_FAILURE",
    "INGRESS_FAILURE",
    "SCIENTIFIC_REPLAY_FAILURE",
    "RECONCILIATION_FAILURE",
    "SEMANTIC_IDENTITY_FAILURE",
    "SERIALIZATION_FAILURE",
    "PUBLICATION_FAILURE",
    "COLLISION_FAILURE",
)

_SHA256_IDENTITY = re.compile(r"sha256:[0-9a-f]{64}\Z")


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayProductionInvocationResult:
    execution_release_result: (
        Generation2BTradeLevelSizingReplayExecutionReleaseResult
    )
    replay_semantic_identity: str
    replay_artifact_identity: str
    output_path: Path
    published: bool

    def __post_init__(self) -> None:
        if not isinstance(
            self.execution_release_result,
            Generation2BTradeLevelSizingReplayExecutionReleaseResult,
        ):
            raise TypeError("execution_release_result has wrong type")
        if _SHA256_IDENTITY.fullmatch(self.replay_semantic_identity) is None:
            raise ValueError("replay_semantic_identity must be sha256 identity")
        if _SHA256_IDENTITY.fullmatch(self.replay_artifact_identity) is None:
            raise ValueError("replay_artifact_identity must be sha256 identity")
        if not isinstance(self.output_path, Path):
            raise TypeError("output_path must be Path")
        if not isinstance(self.published, bool):
            raise TypeError("published must be bool")


def _verify_release_authority(
    authority: Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
) -> None:
    if not isinstance(
        authority,
        Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
    ):
        raise TypeError("execution_release_authority has wrong type")

    exact = {
        "execution_release_authority_identity": (
            GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY
        ),
        "scientific_replay_code_commit": (
            GENERATION2B_SIZING_REPLAY_SCIENTIFIC_COMMIT
        ),
        "replay_authority_identity": (
            GENERATION2B_SIZING_REPLAY_AUTHORITY_IDENTITY
        ),
        "generation2b_semantic_result_identity": (
            GENERATION2B_SEMANTIC_RESULT_IDENTITY
        ),
        "generation2b_artifact_identity": GENERATION2B_ARTIFACT_IDENTITY,
        "generation2b_artifact_sha256": (
            GENERATION2B_SIZING_REPLAY_G2B_ARTIFACT_SHA256
        ),
        "generation2b_execution_manifest_identity": (
            GENERATION2B_EXECUTION_MANIFEST_IDENTITY
        ),
        "generation2a_normalized_result_identity": (
            GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ),
        "generation2b_phase2b_batch_result_identity": (
            GENERATION2B_PHASE2B_BATCH_RESULT_IDENTITY
        ),
        "generation2b_sizing_evaluator_code_identity": (
            GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY
        ),
        "target_risk_fraction": (
            GENERATION2B_SIZING_REPLAY_TARGET_RISK_FRACTION
        ),
        "strategy_hypothesis_ids": GENERATION2B_SIZING_REPLAY_STRATEGY_IDS,
        "ledger_identities": GENERATION2B_REPLAY_LEDGER_IDENTITIES,
        "per_ledger_row_counts": GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS,
        "source_row_count": GENERATION2B_SIZING_REPLAY_SOURCE_ROW_COUNT,
        "decimal_context_authority": (
            GENERATION2B_REPLAY_DECIMAL_CONTEXT_AUTHORITY
        ),
        "production_destination": (
            GENERATION2B_SIZING_REPLAY_CANONICAL_OUTPUT_PATH
        ),
    }
    for field_name, expected in exact.items():
        if getattr(authority, field_name) != expected:
            raise ValueError(f"{field_name} mismatch")


def invoke_generation2b_trade_level_sizing_replay_production(
    *,
    invocation_authority_identity: str,
    scientific_replay_commit: str,
    execution_release_commit: str,
    execution_release_authority: (
        Generation2BTradeLevelSizingReplayExecutionReleaseAuthority
    ),
    ledgers: Mapping[
        str,
        tuple[Generation2BTradeLevelSizingSourceRow, ...],
    ],
    expected_reconciliation: tuple[
        Generation2BTradeLevelSizingReplayReconciliation, ...
    ],
    results_root: Path = Path("results"),
    enforce_production_inventory: bool = True,
) -> Generation2BTradeLevelSizingReplayProductionInvocationResult:
    """Verify frozen authority, then delegate to the release boundary."""
    if invocation_authority_identity != (
        GENERATION2B_SIZING_REPLAY_INVOCATION_AUTHORITY_IDENTITY
    ):
        raise ValueError("invocation_authority_identity mismatch")
    if scientific_replay_commit != (
        GENERATION2B_SIZING_REPLAY_SCIENTIFIC_COMMIT
    ):
        raise ValueError("scientific_replay_commit mismatch")
    if execution_release_commit != (
        GENERATION2B_SIZING_REPLAY_EXECUTION_RELEASE_COMMIT
    ):
        raise ValueError("execution_release_commit mismatch")
    if not isinstance(results_root, Path):
        raise TypeError("results_root must be Path")

    _verify_release_authority(execution_release_authority)

    release_result = execute_generation2b_trade_level_sizing_replay_release(
        authority=execution_release_authority,
        authorized_release_orchestration_commit=execution_release_commit,
        ledgers=ledgers,
        expected_reconciliation=expected_reconciliation,
        results_root=results_root,
        enforce_production_inventory=enforce_production_inventory,
    )
    if not isinstance(
        release_result,
        Generation2BTradeLevelSizingReplayExecutionReleaseResult,
    ):
        raise TypeError("execution release returned wrong result type")

    expected_output_path = results_root / (
        GENERATION2B_SIZING_REPLAY_CANONICAL_OUTPUT_PATH.relative_to("results")
    )
    if release_result.output_path != expected_output_path:
        raise ValueError("canonical output path mismatch")
    if (
        _SHA256_IDENTITY.fullmatch(release_result.semantic_result_identity)
        is None
    ):
        raise ValueError("release semantic identity must be sha256 identity")
    if _SHA256_IDENTITY.fullmatch(release_result.artifact_identity) is None:
        raise ValueError("release artifact identity must be sha256 identity")

    return Generation2BTradeLevelSizingReplayProductionInvocationResult(
        execution_release_result=release_result,
        replay_semantic_identity=release_result.semantic_result_identity,
        replay_artifact_identity=release_result.artifact_identity,
        output_path=release_result.output_path,
        published=release_result.published,
    )
