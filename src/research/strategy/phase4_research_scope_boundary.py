"""Frozen Phase-4 research scope boundary."""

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
class Phase4ResearchScopeBoundary:
    """
    Frozen research scope boundary for Phase-4.

    This boundary intentionally does not:
    - generate trading signals;
    - define execution rules;
    - optimize parameters;
    - deploy strategies;
    - mutate Phase3B evidence.

    It only binds the controlled research lineage:

        strategy research identity
                ->
        research scope identity
    """

    strategy_research_identity: str
    research_scope_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.strategy_research_identity
        )
        _require_sha256(
            self.research_scope_identity
        )
