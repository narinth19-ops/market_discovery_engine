"""Frozen Phase-4 validated research artifact boundary."""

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
class Phase4ValidatedResearchArtifactBoundary:
    """
    Frozen boundary for validated Phase-4 research artifacts.

    This boundary intentionally does not:
    - create trading strategies;
    - execute strategies;
    - optimize parameters;
    - mutate validated evidence;
    - create new scientific claims.

    It only binds the controlled lineage:

        research validation identity
                    ->
        validated research artifact identity
    """

    research_validation_identity: str
    validated_research_artifact_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_validation_identity
        )
        _require_sha256(
            self.validated_research_artifact_identity
        )
