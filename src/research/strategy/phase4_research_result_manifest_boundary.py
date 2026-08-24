"""Frozen Phase-4 research result manifest boundary."""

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
class Phase4ResearchResultManifestBoundary:
    """
    Frozen manifest boundary for Phase-4 research results.

    This boundary intentionally does not:
    - alter research results;
    - create strategy rules;
    - create execution logic;
    - introduce new claims;
    - bypass validation lineage.

    It only binds the controlled lineage:

        research result identity
                ->
        research result manifest identity
    """

    research_result_identity: str
    research_result_manifest_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.research_result_identity
        )
        _require_sha256(
            self.research_result_manifest_identity
        )
