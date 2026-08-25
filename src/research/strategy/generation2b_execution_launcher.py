"""Generation-2B corrected execution launcher authority boundary."""

from __future__ import annotations

from dataclasses import dataclass, fields
from decimal import Decimal
import json
import os
from pathlib import Path
from typing import Mapping

from .generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
    load_generation2a_ledger,
)
from .generation2a_normalized_result import (
    Generation2ANormalizedBatchResult,
    Generation2ANormalizedStrategyResult,
    compute_generation2a_normalized_result_identity,
)
from .generation2b_execution_result import (
    Generation2BExecutionArtifactResult,
    compute_generation2b_execution_result_identity,
)
from .generation2b_execution_materializer import (
    materialize_generation2b_execution_result,
)
from .generation2b_execution_runner import (
    run_generation2b_execution,
)
from .generation2b_risk_normalized_reconciliation import (
    Generation2AReconciliationReference,
)


CORRECTED_EXECUTION_MANIFEST_IDENTITY = (
    "sha256:"
    "d9b48ce549102049cace185852ae1a926c0eb604b92d40854bdb76c9888a3cfc"
)

GENERATION2A_NORMALIZED_RESULT_IDENTITY = (
    "sha256:"
    "6f3fe56780e5b203bf7bc7034561859d961bede85a342ce871b38a6cbf4517e9"
)

CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY = (
    "sha256:"
    "c4f72c963e320bc6a5e4c0c910519d53af61667a315705fe19019ed700fb8ed0"
)

GENERATION2B_STRATEGY_IDS = GENERATION2A_STRATEGY_IDS

GENERATION2A_NORMALIZED_RESULT_PATH = Path(
    "docs/strategy-research/generation-2a/"
    "02-normalized-result.json"
)

CORRECTED_PHASE2B_LEDGER_DIRECTORY = Path(
    "results/strategy_research/phase_2b/"
    "e5376b7e3890bf3663910f5344f0f632857f0ccbfce650ff9efa906b507d8abc/"
    "trade_ledgers"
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
        or any(
            char not in "0123456789abcdef"
            for char in value[7:]
        )
    ):
        raise ValueError(
            f"{name} must be sha256 identity"
        )

    return value


@dataclass(frozen=True)
class Generation2BExecutionLaunchAuthority:
    execution_manifest_identity: str
    generation2a_normalized_result_identity: str
    phase2b_batch_result_identity: str
    ledger_identities: tuple[
        tuple[str, str],
        ...,
    ]

    def __post_init__(self) -> None:
        _require_sha256(
            self.execution_manifest_identity,
            "execution_manifest_identity",
        )
        _require_sha256(
            self.generation2a_normalized_result_identity,
            "generation2a_normalized_result_identity",
        )
        _require_sha256(
            self.phase2b_batch_result_identity,
            "phase2b_batch_result_identity",
        )

        if (
            self.execution_manifest_identity
            != CORRECTED_EXECUTION_MANIFEST_IDENTITY
        ):
            raise ValueError(
                "corrected Generation-2B execution manifest "
                "identity mismatch"
            )

        if (
            self.generation2a_normalized_result_identity
            != GENERATION2A_NORMALIZED_RESULT_IDENTITY
        ):
            raise ValueError(
                "Generation-2A normalized result identity mismatch"
            )

        if (
            self.phase2b_batch_result_identity
            != CORRECTED_PHASE2B_BATCH_RESULT_IDENTITY
        ):
            raise ValueError(
                "corrected Phase-2B batch result identity mismatch"
            )

        if not isinstance(self.ledger_identities, tuple):
            raise TypeError(
                "ledger_identities must be tuple"
            )

        observed = tuple(
            item[0]
            for item in self.ledger_identities
        )

        if observed != GENERATION2B_STRATEGY_IDS:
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


def _reconstruct_generation2a_reconciliation_references(
    document: Mapping[str, object],
) -> tuple[Generation2AReconciliationReference, ...]:
    if not isinstance(document, Mapping):
        raise TypeError(
            "Generation-2A result document must be mapping"
        )

    observed_identity = document.get(
        "generation2a_normalized_result_identity"
    )

    if (
        observed_identity
        != GENERATION2A_NORMALIZED_RESULT_IDENTITY
    ):
        raise ValueError(
            "Generation-2A normalized result identity mismatch"
        )

    if (
        document.get("generation2b_research_supported")
        is not True
    ):
        raise ValueError(
            "Generation-2A result does not authorize "
            "Generation-2B research"
        )

    strategy_results = document.get("strategy_results")

    if not isinstance(strategy_results, list):
        raise TypeError(
            "strategy_results must be list"
        )

    observed_ids = tuple(
        item.get("strategy_hypothesis_id")
        for item in strategy_results
        if isinstance(item, Mapping)
    )

    if observed_ids != GENERATION2B_STRATEGY_IDS:
        raise ValueError(
            "Generation-2A result must match exact "
            "Generation-2B family and order"
        )

    typed_strategy_results = tuple(
        Generation2ANormalizedStrategyResult(
            **dict(item)
        )
        for item in strategy_results
    )

    typed_result = Generation2ANormalizedBatchResult(
        result_version=document["result_version"],
        execution_manifest_identity=(
            document["execution_manifest_identity"]
        ),
        strategy_results=typed_strategy_results,
        generation2b_research_supported=(
            document["generation2b_research_supported"]
        ),
    )

    computed_identity = (
        compute_generation2a_normalized_result_identity(
            typed_result
        )
    )

    if (
        computed_identity
        != GENERATION2A_NORMALIZED_RESULT_IDENTITY
    ):
        raise ValueError(
            "Generation-2A semantic identity mismatch"
        )

    references = []

    for item in strategy_results:
        if not isinstance(item, Mapping):
            raise TypeError(
                "Generation-2A strategy result must be mapping"
            )

        references.append(
            Generation2AReconciliationReference(
                strategy_hypothesis_id=str(
                    item["strategy_hypothesis_id"]
                ),
                classification=str(
                    item["classification"]
                ),
                normalized_cumulative=Decimal(
                    str(item["normalized_cumulative"])
                ),
                normalized_mean=Decimal(
                    str(item["normalized_mean"])
                ),
                early=Decimal(
                    str(item["early"])
                ),
                middle=Decimal(
                    str(item["middle"])
                ),
                late=Decimal(
                    str(item["late"])
                ),
                second_half=Decimal(
                    str(item["second_half"])
                ),
                positive_year_count=int(
                    item["positive_year_count"]
                ),
                negative_year_count=int(
                    item["negative_year_count"]
                ),
                active_year_count=int(
                    item["active_year_count"]
                ),
                nonpositive_rolling_window_count=int(
                    item[
                        "nonpositive_rolling_window_count"
                    ]
                ),
                rolling_window_count=int(
                    item["rolling_window_count"]
                ),
                top_one_percent_count=int(
                    item["top_one_percent_count"]
                ),
                top_one_percent_contribution=Decimal(
                    str(
                        item[
                            "top_one_percent_contribution"
                        ]
                    )
                ),
                cumulative_excluding_top_one_percent=(
                    Decimal(
                        str(
                            item[
                                "cumulative_excluding_top_one_percent"
                            ]
                        )
                    )
                ),
            )
        )

    return tuple(references)


def _resolve_ledger_paths(
    *,
    ledger_directory: Path,
    ledger_identities: tuple[
        tuple[str, str],
        ...,
    ],
) -> dict[str, Path]:
    if not isinstance(ledger_directory, Path):
        raise TypeError(
            "ledger_directory must be Path"
        )

    if not isinstance(ledger_identities, tuple):
        raise TypeError(
            "ledger_identities must be tuple"
        )

    observed = tuple(
        strategy_id
        for strategy_id, _ in ledger_identities
    )

    if observed != GENERATION2B_STRATEGY_IDS:
        raise ValueError(
            "ledger identities must match exact "
            "Generation-2B family and order"
        )

    paths: dict[str, Path] = {}

    for strategy_id, identity in ledger_identities:
        _require_sha256(
            identity,
            f"{strategy_id} ledger identity",
        )

        paths[strategy_id] = (
            ledger_directory
            / f"{strategy_id}.csv"
        )

    return paths


def _serialize_generation2b_execution_artifact(
    artifact: Generation2BExecutionArtifactResult,
    execution_result_identity: str,
) -> bytes:
    if not isinstance(
        artifact,
        Generation2BExecutionArtifactResult,
    ):
        raise TypeError(
            "artifact must be "
            "Generation2BExecutionArtifactResult"
        )

    _require_sha256(
        execution_result_identity,
        "execution_result_identity",
    )

    document = {
        "execution_result_identity": (
            execution_result_identity
        ),
        "result_version": artifact.result_version,
        "execution_manifest_identity": (
            artifact.execution_manifest_identity
        ),
        "phase2b_batch_result_identity": (
            artifact.phase2b_batch_result_identity
        ),
        "ledger_identities": [
            {
                "strategy_hypothesis_id": strategy_id,
                "ledger_identity": identity,
            }
            for strategy_id, identity
            in artifact.ledger_identities
        ],
        "target_risk_fraction": (
            artifact.target_risk_fraction
        ),
        "strategy_results": [
            {
                field.name: getattr(item, field.name)
                for field in fields(type(item))
            }
            for item in artifact.strategy_results
        ],
        "reconciliation_results": [
            {
                field.name: getattr(item, field.name)
                for field in fields(type(item))
            }
            for item in artifact.reconciliation_results
        ],
    }

    return (
        json.dumps(
            document,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
        + b"\n"
    )


@dataclass(frozen=True)
class Generation2BExecutionLaunchResult:
    execution_result_identity: str
    result_path: Path

    def __post_init__(self) -> None:
        _require_sha256(
            self.execution_result_identity,
            "execution_result_identity",
        )

        if not isinstance(self.result_path, Path):
            raise TypeError(
                "result_path must be Path"
            )


def _write_new_result_artifact(
    target: Path,
    payload: bytes,
) -> None:
    """Write a new result artifact without overwriting existing authority."""

    if not isinstance(target, Path):
        raise TypeError("target must be Path")

    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")

    target.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    flags = (
        os.O_WRONLY
        | os.O_CREAT
        | os.O_EXCL
    )

    fd = os.open(
        target,
        flags,
        0o644,
    )

    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
    except Exception:
        try:
            target.unlink()
        except FileNotFoundError:
            pass
        raise


def launch_generation2b_corrected_execution(
    *,
    authority: Generation2BExecutionLaunchAuthority,
    result_path: Path,
) -> Generation2BExecutionLaunchResult:
    """
    Execute the frozen corrected Generation-2B orchestration pipeline.

    Authority and all immutable upstream inputs are verified before
    publication. Result publication is write-once.
    """

    if not isinstance(
        authority,
        Generation2BExecutionLaunchAuthority,
    ):
        raise TypeError(
            "authority must be "
            "Generation2BExecutionLaunchAuthority"
        )

    if not isinstance(result_path, Path):
        raise TypeError(
            "result_path must be Path"
        )

    # Fail before scientific execution if publication authority
    # already exists.
    if result_path.exists():
        raise FileExistsError(result_path)

    g2a_document = json.loads(
        GENERATION2A_NORMALIZED_RESULT_PATH.read_text()
    )

    g2a_references = (
        _reconstruct_generation2a_reconciliation_references(
            g2a_document
        )
    )

    ledger_paths = _resolve_ledger_paths(
        ledger_directory=(
            CORRECTED_PHASE2B_LEDGER_DIRECTORY
        ),
        ledger_identities=authority.ledger_identities,
    )

    ledgers = {}

    for strategy_id, expected_identity in (
        authority.ledger_identities
    ):
        ledgers[strategy_id] = load_generation2a_ledger(
            path=ledger_paths[strategy_id],
            strategy_id=strategy_id,
            expected_identity=expected_identity,
        )

    execution_result = run_generation2b_execution(
        execution_manifest_identity=(
            authority.execution_manifest_identity
        ),
        ledgers=ledgers,
        g2a_references=g2a_references,
    )

    artifact = materialize_generation2b_execution_result(
        execution_result=execution_result,
        phase2b_batch_result_identity=(
            authority.phase2b_batch_result_identity
        ),
        ledger_identities=authority.ledger_identities,
    )

    execution_result_identity = (
        compute_generation2b_execution_result_identity(
            artifact
        )
    )

    payload = (
        _serialize_generation2b_execution_artifact(
            artifact,
            execution_result_identity,
        )
    )

    _write_new_result_artifact(
        result_path,
        payload,
    )

    return Generation2BExecutionLaunchResult(
        execution_result_identity=(
            execution_result_identity
        ),
        result_path=result_path,
    )
