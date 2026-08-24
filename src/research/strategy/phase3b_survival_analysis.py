"""Frozen survival analysis boundary for Phase-3B robustness."""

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
class Phase3BSurvivalAnalysis:
    """
    Frozen identity boundary for Phase 3B survival analysis.

    This boundary intentionally does not:
    - compute survival statistics;
    - modify stability conclusions;
    - create new candidate identities;
    - alter Phase 3B artifacts.

    It only binds the approved lineage boundary:

    stability analysis -> survival analysis.
    """

    stability_analysis_identity: str
    survival_analysis_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.stability_analysis_identity
        )

        _require_sha256(
            self.survival_analysis_identity
        )
