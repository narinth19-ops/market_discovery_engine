"""Frozen Phase-4 research validation boundary."""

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
class Phase4ResearchValidationBoundary:
    """
    Frozen validation boundary for Phase-4 research.

    This boundary intentionally does not:
    - execute strategies;
    - generate trading signals;
    - optimize parameters;
    - mutate research artifacts;
    - alter Phase3B evidence.

    It only binds the controlled lineage:

        research artifact manifest identity
                    ->
        research validation identity
    """

    research_artifact_manifest_identity: str
    research_validation_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_artifact_manifest_identity
        )
        _require_sha256(
            self.research_validation_identity
        )
