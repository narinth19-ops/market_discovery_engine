from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class CandidateDiscoveryConfig:
    dimensions: dict[str, list[Any]]
    signal_filters: list[dict[str, Any]]
    include_single_dimension: bool = False
    max_depth: int | None = None


class CandidateDiscoveryConfigLoader:
    def load(self, path: str | Path) -> CandidateDiscoveryConfig:
        path = Path(path)

        with path.open("r", encoding="utf-8") as file:
            raw = yaml.safe_load(file) or {}

        section = raw.get("candidate_discovery", raw)

        dimensions = section.get("dimensions")
        if not dimensions:
            raise ValueError("Candidate discovery config requires dimensions")

        return CandidateDiscoveryConfig(
            dimensions={key: list(values) for key, values in dimensions.items()},
            signal_filters=list(
                section.get("signal_filters", [])
            ),
            include_single_dimension=bool(
                section.get("include_single_dimension", False)
            ),
            max_depth=section.get("max_depth"),
        )
