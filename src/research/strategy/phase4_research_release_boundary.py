"""Frozen Phase-4 research release boundary."""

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
class Phase4ResearchReleaseBoundary:
    """
    Frozen release boundary for Phase-4 research.

    This boundary intentionally does not:
    - publish scientific claims;
    - deploy strategies;
    - create execution artifacts;
    - mutate research results.

    It only binds the controlled lineage:

        research result manifest identity
                    ->
        research release identity
    """

    research_result_manifest_identity: str
    research_release_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_result_manifest_identity
        )
        _require_sha256(
            self.research_release_identity
        )
