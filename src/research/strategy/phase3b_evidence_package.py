"""Frozen evidence package boundary for Phase-3B robustness."""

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
class Phase3BEvidencePackage:
    """
    Frozen identity boundary for Phase 3B evidence packaging.

    This boundary intentionally does not:
    - materialize new evidence;
    - modify evidence lineage;
    - inspect research outcomes;
    - promote findings.

    It only binds the approved lineage boundary:

    evidence assembly -> evidence package.
    """

    evidence_assembly_identity: str
    package_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.evidence_assembly_identity
        )

        _require_sha256(
            self.package_identity
        )
