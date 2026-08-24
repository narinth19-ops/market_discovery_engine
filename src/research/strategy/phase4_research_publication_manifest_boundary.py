"""Frozen Phase-4 research publication manifest boundary."""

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
class Phase4ResearchPublicationManifestBoundary:
    """
    Frozen publication manifest boundary for Phase-4 research.

    This boundary intentionally does not:
    - modify published research;
    - add scientific claims;
    - create strategy artifacts;
    - create execution artifacts.

    It only binds the controlled lineage:

        research publication identity
                    ->
        research publication manifest identity
    """

    research_publication_identity: str
    research_publication_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_publication_identity
        )
        _require_sha256(
            self.research_publication_manifest_identity
        )
