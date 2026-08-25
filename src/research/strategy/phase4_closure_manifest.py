"""Frozen closure manifest boundary for Phase-4 research."""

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
class Phase4ClosureManifest:
    """
    Frozen terminal closure manifest for Phase-4 research.

    This boundary intentionally does not:
    - modify publication artifacts;
    - create new research claims;
    - create strategies;
    - create execution logic.

    It only binds the terminal controlled lineage:

        publication verification identity
                    ->
        Phase4 closure manifest identity
    """

    publication_verification_identity: str
    phase4_closure_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.publication_verification_identity
        )
        _require_sha256(
            self.phase4_closure_manifest_identity
        )
