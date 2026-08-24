"""Frozen attestation closure identity boundary for Phase-3B robustness."""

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
class Phase3BAttestationClosure:
    """
    Frozen terminal closure boundary for Phase-3B.

    This boundary intentionally does not:
    - publish externally;
    - deploy artifacts;
    - modify release contents;
    - create scientific claims.

    It only binds the terminal controlled lineage:

        release verification -> attestation closure
    """

    release_verification_identity: str
    closure_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.release_verification_identity
        )
        _require_sha256(
            self.closure_identity
        )
