"""Frozen publication attestation identity boundary for Phase-3B robustness."""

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
class Phase3BPublicationAttestation:
    """
    Frozen identity boundary for Phase-3B publication attestation.

    This boundary intentionally does not:
    - publish artifacts;
    - modify publication package;
    - approve external distribution;
    - create new scientific claims.

    It only binds the controlled lineage boundary:

        publication package -> attestation
    """

    publication_package_identity: str
    attestation_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.publication_package_identity
        )
        _require_sha256(
            self.attestation_identity
        )
