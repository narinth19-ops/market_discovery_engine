"""Reproducible Phase 3B execution authority issuance boundary."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


_SHA256_IDENTITY = re.compile(r"^sha256:[0-9a-f]{64}$")
_COMMIT_IDENTITY = re.compile(r"^[0-9a-f]{40}$")


def _require_sha256(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_IDENTITY.fullmatch(value) is None
    ):
        raise ValueError(
            "identity must be sha256:<64 lowercase hex>"
        )
    return value


def _require_commit(value: str) -> str:
    if (
        not isinstance(value, str)
        or _COMMIT_IDENTITY.fullmatch(value) is None
    ):
        raise ValueError(
            "repository authority commit must be 40 lowercase hex"
        )
    return value


def _canonical_identity(preimage: dict[str, object]) -> str:
    encoded = json.dumps(
        preimage,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class Phase3BInvocationAuthority:
    preimage: dict[str, object]
    identity: str


@dataclass(frozen=True)
class Phase3BExecutionAttempt:
    preimage: dict[str, object]
    identity: str


def issue_phase3b_invocation_authority(
    *,
    repository_authority_commit: str,
    launcher_identity: str,
    runner_identity: str,
    phase_3_run_manifest_identity: str,
) -> Phase3BInvocationAuthority:
    _require_commit(repository_authority_commit)
    _require_sha256(launcher_identity)
    _require_sha256(runner_identity)
    _require_sha256(phase_3_run_manifest_identity)

    preimage = {
        "authority_version": 2,
        "launcher_identity": launcher_identity,
        "phase_3_run_manifest_identity": phase_3_run_manifest_identity,
        "repository_authority_commit": repository_authority_commit,
        "runner_identity": runner_identity,
    }

    return Phase3BInvocationAuthority(
        preimage=preimage,
        identity=_canonical_identity(preimage),
    )


def issue_phase3b_execution_attempt(
    *,
    invocation_authority_identity: str,
    repository_authority_commit: str,
    phase_3_run_manifest_identity: str,
    phase_3_protocol_identity: str,
    cost_grid_identity: str,
    robustness_metric_contract_identity: str,
    segmentation_contract_identity: str,
    classification_contract_identity: str,
) -> Phase3BExecutionAttempt:
    _require_sha256(invocation_authority_identity)
    _require_commit(repository_authority_commit)
    _require_sha256(phase_3_run_manifest_identity)
    _require_sha256(phase_3_protocol_identity)
    _require_sha256(cost_grid_identity)
    _require_sha256(robustness_metric_contract_identity)
    _require_sha256(segmentation_contract_identity)
    _require_sha256(classification_contract_identity)

    preimage = {
        "attempt_version": 2,
        "classification_contract_identity": classification_contract_identity,
        "cost_grid_identity": cost_grid_identity,
        "invocation_authority_identity": invocation_authority_identity,
        "phase_3_protocol_identity": phase_3_protocol_identity,
        "phase_3_run_manifest_identity": phase_3_run_manifest_identity,
        "repository_authority_commit": repository_authority_commit,
        "robustness_metric_contract_identity": robustness_metric_contract_identity,
        "segmentation_contract_identity": segmentation_contract_identity,
    }

    return Phase3BExecutionAttempt(
        preimage=preimage,
        identity=_canonical_identity(preimage),
    )
