from __future__ import annotations

from src.research.base import ResearchHypothesis
from src.research.month_effect import MonthEffectResearch
from src.research.session_effect import SessionEffectResearch
from src.research.weekday_effect import WeekdayEffectResearch


RESEARCH_REGISTRY: dict[str, type[ResearchHypothesis]] = {
    "session_effect": SessionEffectResearch,
    "weekday_effect": WeekdayEffectResearch,
    "month_effect": MonthEffectResearch,
}


def list_research() -> list[str]:
    return sorted(RESEARCH_REGISTRY.keys())


def create_research(name: str) -> ResearchHypothesis:
    if name not in RESEARCH_REGISTRY:
        raise ValueError(f"Unknown research hypothesis: {name}")

    return RESEARCH_REGISTRY[name]()
