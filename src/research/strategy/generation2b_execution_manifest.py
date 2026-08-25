"""Generation-2B pre-execution manifest authority."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")

GENERATION2B_STRATEGY_IDS = (
    "STRAT_G1_0001_V1",
    "STRAT_G1_0013_V1",
    "STRAT_G1_0002_V1",
    "STRAT_G1_0016_V1",
    "STRAT_G1_0019_V1",
    "STRAT_G1_0024_V1",
    "STRAT_G1_0027_V1",
    "STRAT_G1_0023_V1",
    "STRAT_G1_0022_V1",
)

TARGET_RISK_FRACTION = "0.001"
EXECUTION_STATUS = "AUTHORIZED_NOT_EXECUTED"


def _require_sha256(
    value: str,
    name: str,
) -> str:
    if (
        not isinstance(value, str)
        or _SHA256.fullmatch(value) is None
    ):
        raise ValueError(
            f"{name} must be sha256 identity"
        )

    return value


def _require_repository_commit(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError(
            "repository_commit must be git commit identity"
        )

    if re.fullmatch(r"[0-9a-f]{40}", value) is None:
        raise ValueError(
            "repository_commit must be 40 lowercase hex characters"
        )

    return value


@dataclass(frozen=True)
class Generation2BExecutionManifest:
    manifest_version: int
    generation2a_normalized_result_identity: str
    strategy_hypothesis_ids: tuple[str, ...]
    target_risk_fraction: str
    sizing_evaluator_code_identity: str
    batch_evaluator_code_identity: str
    reconciliation_code_identity: str
    repository_commit: str
    execution_status: str

    def __post_init__(self) -> None:
        if (
            isinstance(self.manifest_version, bool)
            or not isinstance(self.manifest_version, int)
            or self.manifest_version != 1
        ):
            raise ValueError(
                "manifest_version must be 1"
            )

        _require_sha256(
            self.generation2a_normalized_result_identity,
            "generation2a_normalized_result_identity",
        )
        _require_sha256(
            self.sizing_evaluator_code_identity,
            "sizing_evaluator_code_identity",
        )
        _require_sha256(
            self.batch_evaluator_code_identity,
            "batch_evaluator_code_identity",
        )
        _require_sha256(
            self.reconciliation_code_identity,
            "reconciliation_code_identity",
        )

        if (
            not isinstance(
                self.strategy_hypothesis_ids,
                tuple,
            )
            or self.strategy_hypothesis_ids
            != GENERATION2B_STRATEGY_IDS
        ):
            raise ValueError(
                "strategy_hypothesis_ids must match "
                "exact frozen Generation-2B family"
            )

        if self.target_risk_fraction != TARGET_RISK_FRACTION:
            raise ValueError(
                "target_risk_fraction must be 0.001"
            )

        _require_repository_commit(
            self.repository_commit
        )

        if self.execution_status != EXECUTION_STATUS:
            raise ValueError(
                "execution_status must be "
                "AUTHORIZED_NOT_EXECUTED"
            )


def _manifest_preimage(
    manifest: Generation2BExecutionManifest,
) -> dict[str, object]:
    return {
        "batch_evaluator_code_identity":
            manifest.batch_evaluator_code_identity,
        "execution_status":
            manifest.execution_status,
        "generation2a_normalized_result_identity":
            manifest.generation2a_normalized_result_identity,
        "manifest_version":
            manifest.manifest_version,
        "reconciliation_code_identity":
            manifest.reconciliation_code_identity,
        "repository_commit":
            manifest.repository_commit,
        "sizing_evaluator_code_identity":
            manifest.sizing_evaluator_code_identity,
        "strategy_hypothesis_ids":
            list(manifest.strategy_hypothesis_ids),
        "target_risk_fraction":
            manifest.target_risk_fraction,
    }


def compute_generation2b_execution_manifest_identity(
    manifest: Generation2BExecutionManifest,
) -> str:
    if not isinstance(
        manifest,
        Generation2BExecutionManifest,
    ):
        raise TypeError(
            "manifest must be Generation2BExecutionManifest"
        )

    payload = json.dumps(
        _manifest_preimage(manifest),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return (
        "sha256:"
        + hashlib.sha256(payload).hexdigest()
    )
