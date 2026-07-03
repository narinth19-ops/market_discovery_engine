from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ResearchResult:
    hypothesis: str

    sample_size: int

    statistic: float

    p_value: float

    significant: bool

    notes: str = ""

    mean: float | None = None
    median: float | None = None
    std: float | None = None
    win_rate: float | None = None
