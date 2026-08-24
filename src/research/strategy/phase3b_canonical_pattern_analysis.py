"""Frozen canonical pattern analysis boundary for Phase 3B robustness."""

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
class Phase3BCanonicalPatternAnalysis:
    """
    Frozen authority boundary for Phase 3B canonical analysis.

    This object intentionally does not:
    - merge candidates;
    - assign clusters;
    - inspect outcomes;
    - recompute robustness metrics.

    It only binds canonical analysis authority.
    """

    phase3_batch_result_identity: str
    pattern_identity: str
    cluster_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.phase3_batch_result_identity
        )
        _require_sha256(
            self.pattern_identity
        )
        _require_sha256(
            self.cluster_identity
        )
