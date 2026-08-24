"""Frozen Phase-4 strategy research handoff boundary."""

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
class Phase4StrategyResearchBoundary:
    """
    Frozen strategy research boundary for Phase-4.

    This boundary intentionally does not:
    - generate trading rules;
    - execute strategies;
    - optimize parameters;
    - mutate Phase3B artifacts.

    It only binds the controlled research lineage:

        Phase4 entry identity -> strategy research identity
    """

    phase4_entry_identity: str
    strategy_research_identity: str

    def __post_init__(self) -> None:
        _require_sha256(
            self.phase4_entry_identity
        )
        _require_sha256(
            self.strategy_research_identity
        )
