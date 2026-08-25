"""Execution-release orchestration for Generation-2B sizing replay."""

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
    GENERATION2B_REPLAY_AUTHORITY_IDENTITY,
    GENERATION2B_REPLAY_LEDGER_IDENTITIES,
    GENERATION2B_REPLAY_OUTPUT_PATH,
    GENERATION2B_REPLAY_SOURCE_ROW_COUNT,
    GENERATION2B_REPLAY_STRATEGY_IDS,
    GENERATION2B_REPLAY_TARGET_RISK_FRACTION,
    GENERATION2B_SEMANTIC_RESULT_IDENTITY,
    GENERATION2B_SIZING_EVALUATOR_CODE_IDENTITY,
    Generation2BTradeLevelSizingReplayAuthority,
    Generation2BTradeLevelSizingReplayPublicationResult,
    Generation2BTradeLevelSizingReplayReconciliation,
    Generation2BTradeLevelSizingReplayResult,
    Generation2BTradeLevelSizingSourceRow,
    compute_generation2b_trade_level_sizing_replay_identity,
    publish_generation2b_trade_level_sizing_replay,
    replay_generation2b_trade_level_sizing,
    serialize_generation2b_trade_level_sizing_replay,
)


GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY = (
    "sha256:5295da97f54d18f8d9fdc648d6bfcc57"
    "b6a6ddc0a207781617612b632a685e81"
)
GENERATION2B_REPLAY_SCIENTIFIC_CODE_COMMIT = (
    "f07f15abfe4c3fdd16134bbaeba893fca18cf5db"
)

GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS = (
    ("STRAT_G1_0001_V1", 59_448),
    ("STRAT_G1_0013_V1", 82_522),
    ("STRAT_G1_0002_V1", 29_376),
    ("STRAT_G1_0016_V1", 64_972),
    ("STRAT_G1_0019_V1", 55_933),
    ("STRAT_G1_0024_V1", 18_403),
    ("STRAT_G1_0027_V1", 87_177),
    ("STRAT_G1_0023_V1", 75_985),
    ("STRAT_G1_0022_V1", 111_098),
)

GENERATION2B_REPLAY_DECIMAL_CONTEXT_AUTHORITY = (
    ("precision", 28),
    ("rounding", "ROUND_HALF_EVEN"),
    ("emin", -999999),
    ("emax", 999999),
    ("capitals", 1),
    ("clamp", 0),
    ("flags_clear_scope", "before_each_trade"),
    (
        "traps",
        (
            ("InvalidOperation", True),
            ("DivisionByZero", True),
            ("Overflow", True),
            ("Underflow", False),
            ("Subnormal", False),
            ("Inexact", False),
            ("Rounded", False),
            ("Clamped", False),
            ("FloatOperation", False),
        ),
    ),
)

_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")


def _require_sha256(value: str, name: str) -> None:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayExecutionReleaseAuthority:
    execution_release_authority_identity: str
    scientific_replay_code_commit: str
    replay_authority_identity: str
    generation2b_semantic_result_identity: str
    generation2b_artifact_identity: str
    generation2b_artifact_sha256: str
    generation2b_execution_manifest_identity: str
    generation2a_normalized_result_identity: str
    generation2b_phase2b_batch_result_identity: str
    generation2b_sizing_evaluator_code_identity: str
    target_risk_fraction: str
    strategy_hypothesis_ids: tuple[str, ...]
    ledger_identities: tuple[tuple[str, str], ...]
    per_ledger_row_counts: tuple[tuple[str, int], ...]
    source_row_count: int
    decimal_context_authority: tuple[tuple[str, object], ...]
    production_destination: Path

    def __post_init__(self) -> None:
        exact_identities = {
            "execution_release_authority_identity": (
                GENERATION2B_REPLAY_EXECUTION_RELEASE_AUTHORITY_IDENTITY
            ),
            "replay_authority_identity": GENERATION2B_REPLAY_AUTHORITY_IDENTITY,
            "generation2b_semantic_result_identity": (
                GENERATION2B_SEMANTIC_RESULT_IDENTITY
            ),
            "generation2b_artifact_identity": GENERATION2B_ARTIFACT_IDENTITY,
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
        }
        for name, expected in exact_identities.items():
            value = getattr(self, name)
            _require_sha256(value, name)
            if value != expected:
                raise ValueError(f"{name} mismatch")

        if self.scientific_replay_code_commit != (
            GENERATION2B_REPLAY_SCIENTIFIC_CODE_COMMIT
        ):
            raise ValueError("scientific_replay_code_commit mismatch")
        if self.generation2b_artifact_sha256 != GENERATION2B_ARTIFACT_SHA256:
            raise ValueError("generation2b_artifact_sha256 mismatch")
        if self.target_risk_fraction != GENERATION2B_REPLAY_TARGET_RISK_FRACTION:
            raise ValueError("target_risk_fraction mismatch")
        if self.strategy_hypothesis_ids != GENERATION2B_REPLAY_STRATEGY_IDS:
            raise ValueError("strategy_hypothesis_ids mismatch")
        if self.ledger_identities != GENERATION2B_REPLAY_LEDGER_IDENTITIES:
            raise ValueError("ledger_identities mismatch")
        if self.per_ledger_row_counts != (
            GENERATION2B_REPLAY_PER_LEDGER_ROW_COUNTS
        ):
            raise ValueError("per_ledger_row_counts mismatch")
        if sum(count for _, count in self.per_ledger_row_counts) != (
            GENERATION2B_REPLAY_SOURCE_ROW_COUNT
        ):
            raise ValueError("per-ledger row count sum mismatch")
        if self.source_row_count != GENERATION2B_REPLAY_SOURCE_ROW_COUNT:
            raise ValueError("source_row_count mismatch")
        if self.decimal_context_authority != (
            GENERATION2B_REPLAY_DECIMAL_CONTEXT_AUTHORITY
        ):
            raise ValueError("decimal_context_authority mismatch")
        if self.production_destination != GENERATION2B_REPLAY_OUTPUT_PATH:
            raise ValueError("production_destination mismatch")


@dataclass(frozen=True)
class Generation2BTradeLevelSizingReplayExecutionReleaseResult:
    execution_release_authority_identity: str
    replay_result: Generation2BTradeLevelSizingReplayResult
    semantic_result_identity: str
    artifact_identity: str
    output_path: Path
    published: bool


def _replay_authority(
    authority: Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
) -> Generation2BTradeLevelSizingReplayAuthority:
    return Generation2BTradeLevelSizingReplayAuthority(
        replay_authority_identity=authority.replay_authority_identity,
        generation2b_execution_manifest_identity=(
            authority.generation2b_execution_manifest_identity
        ),
        generation2a_normalized_result_identity=(
            authority.generation2a_normalized_result_identity
        ),
        generation2b_phase2b_batch_result_identity=(
            authority.generation2b_phase2b_batch_result_identity
        ),
        generation2b_sizing_evaluator_code_identity=(
            authority.generation2b_sizing_evaluator_code_identity
        ),
        generation2b_semantic_result_identity=(
            authority.generation2b_semantic_result_identity
        ),
        generation2b_artifact_identity=authority.generation2b_artifact_identity,
        generation2b_artifact_sha256=authority.generation2b_artifact_sha256,
        target_risk_fraction=authority.target_risk_fraction,
        strategy_hypothesis_ids=authority.strategy_hypothesis_ids,
        ledger_identities=authority.ledger_identities,
        source_row_count=authority.source_row_count,
    )


def _verify_input_inventory(
    authority: Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
    ledgers: Mapping[
        str,
        tuple[Generation2BTradeLevelSizingSourceRow, ...],
    ],
    *,
    enforce_production_inventory: bool,
) -> None:
    if tuple(ledgers) != authority.strategy_hypothesis_ids:
        raise ValueError("ledger family or order mismatch")
    for strategy_id, rows in ledgers.items():
        if not isinstance(rows, tuple) or not rows:
            raise ValueError("each ledger must be non-empty tuple")
        if any(row.strategy_id != strategy_id for row in rows):
            raise ValueError("ledger row strategy mismatch")
        if tuple(row.source_row_index for row in rows) != tuple(
            range(len(rows))
        ):
            raise ValueError("ledger source-row ordering mismatch")
    if enforce_production_inventory:
        observed = tuple(
            (strategy_id, len(ledgers[strategy_id]))
            for strategy_id in authority.strategy_hypothesis_ids
        )
        if observed != authority.per_ledger_row_counts:
            raise ValueError("production per-ledger row count mismatch")
        if sum(count for _, count in observed) != authority.source_row_count:
            raise ValueError("production total row count mismatch")


def _verify_replay_result(
    result: Generation2BTradeLevelSizingReplayResult,
) -> None:
    if not isinstance(result, Generation2BTradeLevelSizingReplayResult):
        raise TypeError("replay result has wrong type")
    if tuple(item.strategy_id for item in result.reconciliation) != (
        GENERATION2B_REPLAY_STRATEGY_IDS
    ):
        raise ValueError("reconciliation family mismatch")
    if not all(item.reconciled for item in result.reconciliation):
        raise ValueError("aggregate reconciliation failed")
    observed_identity = (
        compute_generation2b_trade_level_sizing_replay_identity(result)
    )
    if result.semantic_result_identity != observed_identity:
        raise ValueError("semantic replay identity mismatch")


def execute_generation2b_trade_level_sizing_replay_release(
    *,
    authority: Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
    authorized_release_orchestration_commit: str,
    ledgers: Mapping[
        str,
        tuple[Generation2BTradeLevelSizingSourceRow, ...],
    ],
    expected_reconciliation: tuple[
        Generation2BTradeLevelSizingReplayReconciliation, ...
    ],
    results_root: Path = Path("results"),
    enforce_production_inventory: bool = True,
) -> Generation2BTradeLevelSizingReplayExecutionReleaseResult:
    if not isinstance(
        authority,
        Generation2BTradeLevelSizingReplayExecutionReleaseAuthority,
    ):
        raise TypeError("authority has wrong type")
    if (
        not isinstance(authorized_release_orchestration_commit, str)
        or _COMMIT.fullmatch(authorized_release_orchestration_commit) is None
    ):
        raise ValueError(
            "authorized_release_orchestration_commit must be git identity"
        )
    if not isinstance(results_root, Path):
        raise TypeError("results_root must be Path")

    _verify_input_inventory(
        authority,
        ledgers,
        enforce_production_inventory=enforce_production_inventory,
    )

    replay_result = replay_generation2b_trade_level_sizing(
        authority=_replay_authority(authority),
        authorized_code_commit=authorized_release_orchestration_commit,
        ledgers=ledgers,
        expected_reconciliation=expected_reconciliation,
        enforce_production_inventory=enforce_production_inventory,
    )

    _verify_replay_result(replay_result)

    # Complete canonical serialization before the publisher may mutate disk.
    serialize_generation2b_trade_level_sizing_replay(replay_result)

    publication_result = publish_generation2b_trade_level_sizing_replay(
        replay_result,
        results_root=results_root,
    )
    if not isinstance(
        publication_result,
        Generation2BTradeLevelSizingReplayPublicationResult,
    ):
        raise TypeError("publication result has wrong type")

    expected_path = (
        results_root
        / "strategy_research/generation_2b/"
        "trade_level_sizing_replay.json"
    )
    if publication_result.output_path != expected_path:
        raise ValueError("canonical publication path mismatch")
    if publication_result.semantic_result_identity != (
        replay_result.semantic_result_identity
    ):
        raise ValueError("publication semantic identity mismatch")

    return Generation2BTradeLevelSizingReplayExecutionReleaseResult(
        execution_release_authority_identity=(
            authority.execution_release_authority_identity
        ),
        replay_result=replay_result,
        semantic_result_identity=publication_result.semantic_result_identity,
        artifact_identity=publication_result.artifact_identity,
        output_path=publication_result.output_path,
        published=publication_result.published,
    )
