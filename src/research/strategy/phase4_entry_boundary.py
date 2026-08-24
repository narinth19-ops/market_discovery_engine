"""Frozen Phase-4 entry handoff boundary."""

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
class Phase4EntryBoundary:
    """
    Frozen handoff boundary from Phase3B into Phase4.

    This boundary intentionally does not:
    - generate strategies;
    - execute research;
    - mutate Phase3B artifacts;
    - create trading rules.

    It only binds the controlled transition lineage:

        Phase3B closure manifest -> Phase4 entry identity
    """

    phase3b_closure_manifest_identity: str
    phase4_entry_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.phase3b_closure_manifest_identity
        )
        _require_sha256(
            self.phase4_entry_identity
        )
