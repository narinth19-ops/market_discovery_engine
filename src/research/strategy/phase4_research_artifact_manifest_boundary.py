"""Frozen Phase-4 research artifact manifest boundary."""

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
class Phase4ResearchArtifactManifestBoundary:
    """
    Frozen manifest boundary for Phase-4 research artifacts.

    This boundary intentionally does not:
    - create research artifacts;
    - modify artifact contents;
    - expand research scope;
    - generate strategy execution logic.

    It only binds the controlled lineage:

        research artifact identity
                ->
        research artifact manifest identity
    """

    research_artifact_identity: str
    research_artifact_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_artifact_identity
        )
        _require_sha256(
            self.research_artifact_manifest_identity
        )
