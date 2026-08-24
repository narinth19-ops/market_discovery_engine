"""Frozen stability analysis boundary for Phase-3B robustness."""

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
class Phase3BStabilityAnalysis:
    """
    Frozen identity boundary for Phase 3B stability analysis.

    This boundary intentionally does not:
    - calculate stability metrics;
    - recalculate survival;
    - mutate cluster artifacts;
    - produce new outcomes.

    It only preserves the approved lineage:
    cluster analysis -> stability analysis.
    """

    cluster_analysis_identity: str
    stability_analysis_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.cluster_analysis_identity
        )
        _require_sha256(
            self.stability_analysis_identity
        )
