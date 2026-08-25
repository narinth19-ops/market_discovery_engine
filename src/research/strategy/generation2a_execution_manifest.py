"""Frozen execution manifest for Generation-2A normalized strategy research."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re

from src.research.strategy.generation2a_normalized_ledger_ingress import (
    GENERATION2A_STRATEGY_IDS,
)


_SHA256 = re.compile(r"sha256:[0-9a-f]{64}\Z")
_GIT_COMMIT = re.compile(r"[0-9a-f]{40}\Z")


def _require_sha256(value: str, name: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{name} must be sha256 identity")
    return value


def _require_git_commit(value: str) -> str:
    if not isinstance(value, str) or _GIT_COMMIT.fullmatch(value) is None:
        raise ValueError("repository_commit must be 40 lowercase hex characters")
    return value


@dataclass(frozen=True)
class Generation2AExecutionManifest:
    manifest_version: int
    design_identity: str
    repository_commit: str
    phase2b_batch_result_identity: str
    ledger_identities: tuple[tuple[str, str], ...]
    ledger_ingress_code_identity: str
    normalized_evaluator_code_identity: str
    batch_evaluator_code_identity: str
    primary_outcome: str

    def __post_init__(self) -> None:
        if self.manifest_version != 1:
            raise ValueError("manifest_version must be 1")

        _require_sha256(self.design_identity, "design_identity")
        _require_git_commit(self.repository_commit)
        _require_sha256(
            self.phase2b_batch_result_identity,
            "phase2b_batch_result_identity",
        )
        _require_sha256(
            self.ledger_ingress_code_identity,
            "ledger_ingress_code_identity",
        )
        _require_sha256(
            self.normalized_evaluator_code_identity,
            "normalized_evaluator_code_identity",
        )
        _require_sha256(
            self.batch_evaluator_code_identity,
            "batch_evaluator_code_identity",
        )

        if self.primary_outcome != "gross_barrier_return":
            raise ValueError(
                "primary_outcome must be gross_barrier_return"
            )

        expected = tuple(GENERATION2A_STRATEGY_IDS)

        observed_ids = tuple(
            strategy_id
            for strategy_id, _ in self.ledger_identities
        )

        if observed_ids != expected:
            raise ValueError(
                "ledger identities must match exact Generation-2A family"
            )

        if len(set(observed_ids)) != len(observed_ids):
            raise ValueError("duplicate Generation-2A family member")

        for strategy_id, identity in self.ledger_identities:
            if strategy_id not in GENERATION2A_STRATEGY_IDS:
                raise ValueError("unexpected Generation-2A strategy id")
            _require_sha256(
                identity,
                f"{strategy_id} ledger identity",
            )


def _preimage(
    manifest: Generation2AExecutionManifest,
) -> dict[str, object]:
    return {
        "manifest_version": manifest.manifest_version,
        "design_identity": manifest.design_identity,
        "repository_commit": manifest.repository_commit,
        "phase2b_batch_result_identity": (
            manifest.phase2b_batch_result_identity
        ),
        "ledger_identities": [
            {
                "strategy_id": strategy_id,
                "ledger_identity": identity,
            }
            for strategy_id, identity in manifest.ledger_identities
        ],
        "ledger_ingress_code_identity": (
            manifest.ledger_ingress_code_identity
        ),
        "normalized_evaluator_code_identity": (
            manifest.normalized_evaluator_code_identity
        ),
        "batch_evaluator_code_identity": (
            manifest.batch_evaluator_code_identity
        ),
        "primary_outcome": manifest.primary_outcome,
    }


def compute_generation2a_execution_manifest_identity(
    manifest: Generation2AExecutionManifest,
) -> str:
    payload = json.dumps(
        _preimage(manifest),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")

    return "sha256:" + hashlib.sha256(payload).hexdigest()
