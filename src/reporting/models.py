from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True, frozen=True)
class ReportSection:
    title: str
    content: dict[str, Any]


@dataclass(slots=True, frozen=True)
class ResearchReport:
    title: str
    summary: str

    sections: list[ReportSection] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)
