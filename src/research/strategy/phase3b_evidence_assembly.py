"""Frozen evidence assembly boundary for Phase-3B robustness."""

from __future__ import annotations

from dataclasses import dataclass
import re


_SHA256_PATTERN = re.compile(
    r"^sha256:[0-9a-f]{64}$"
)


def _require_sha256(value: str) -> str:
    if (
        not isinstance(value, str)
        or _SHA256_PATTERN.fullmatch(value) is None
    ):
        raise ValueError(
            "identity must be sha256:<64 lowercase hex>"
        )

    return value


@dataclass(frozen=True)
class Phase3BEvidenceAssembly:
    """
    Frozen identity boundary for Phase 3B evidence assembly.

    This boundary intentionally does not:
    - recompute research evidence;
    - inspect intermediate outcomes;
    - modify candidate lineage;
    - promote research findings.

    It only binds the approved Phase 3B lineage chain:

    execution
        ->
    canonical pattern
        ->
    cluster
        ->
    stability
        ->
    survival
        ->
    evidence assembly
    """

    execution_identity: str
    canonical_pattern_identity: str
    cluster_identity: str
    stability_identity: str
    survival_identity: str
    evidence_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.execution_identity
        )

        _require_sha256(
            self.canonical_pattern_identity
        )

        _require_sha256(
            self.cluster_identity
        )

        _require_sha256(
            self.stability_identity
        )

        _require_sha256(
            self.survival_identity
        )

        _require_sha256(
            self.evidence_identity
        )
