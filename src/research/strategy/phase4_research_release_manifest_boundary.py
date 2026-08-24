"""Frozen Phase-4 research release manifest boundary."""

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
class Phase4ResearchReleaseManifestBoundary:
    """
    Frozen manifest boundary for Phase-4 research releases.

    This boundary intentionally does not:
    - publish research claims;
    - deploy strategies;
    - modify release contents;
    - bypass research validation.

    It only binds the controlled lineage:

        research release identity
                ->
        research release manifest identity
    """

    research_release_identity: str
    research_release_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_release_identity
        )
        _require_sha256(
            self.research_release_manifest_identity
        )
