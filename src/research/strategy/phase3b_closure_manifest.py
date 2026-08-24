"""Frozen closure manifest boundary for Phase-3B robustness."""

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
class Phase3BClosureManifest:
    """
    Frozen closure manifest boundary for Phase-3B.

    This boundary intentionally does not:
    - execute robustness analysis;
    - compute strategy artifacts;
    - modify research outputs;
    - create new scientific claims.

    It only binds the frozen Phase-3B closure lineage:

        Phase3B identity -> closure manifest identity
    """

    phase3b_identity: str
    closure_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.phase3b_identity
        )
        _require_sha256(
            self.closure_manifest_identity
        )
