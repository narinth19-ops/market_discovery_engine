from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RobustnessResult:
    candidate: str

    years_tested: int

    survival_rate: float

    performance_std: float

    robustness_score: float
