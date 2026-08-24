"""Frozen Phase-4 research publication attestation boundary."""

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
class Phase4ResearchPublicationAttestationBoundary:
    """
    Frozen attestation boundary for Phase-4 research publication.

    This boundary intentionally does not:
    - create new research claims;
    - modify publication artifacts;
    - create strategies;
    - create execution logic.

    It only binds the controlled lineage:

        research publication manifest identity
                    ->
        publication attestation identity
    """

    research_publication_manifest_identity: str
    publication_attestation_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_publication_manifest_identity
        )
        _require_sha256(
            self.publication_attestation_identity
        )
