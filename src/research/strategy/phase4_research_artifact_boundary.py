"""Frozen Phase-4 research artifact boundary."""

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
class Phase4ResearchArtifactBoundary:
    """
    Frozen research artifact boundary for Phase-4.

    This boundary intentionally does not:
    - generate trading rules;
    - execute strategies;
    - optimize parameters;
    - mutate Phase3B evidence;
    - expand research scope.

    It only binds the controlled lineage:

        research scope identity
                ->
        research artifact identity
    """

    research_scope_identity: str
    research_artifact_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_scope_identity
        )
        _require_sha256(
            self.research_artifact_identity
        )
