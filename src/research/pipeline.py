from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from src.research.base import ResearchHypothesis, ensure_research_dataset
from src.research.dataset import ResearchDataset
from src.research.registry import create_research


class ResearchPipeline:
    def __init__(self, researches: list[ResearchHypothesis]):
        self.researches = researches

    @classmethod
    def from_names(cls, names: list[str]) -> "ResearchPipeline":
        researches = [create_research(name) for name in names]
        return cls(researches)

    @classmethod
    def from_config(cls, config_path: str | Path) -> "ResearchPipeline":
        with Path(config_path).open() as f:
            config = yaml.safe_load(f)

        return cls.from_names(config["research"])

    def run(self, data: pd.DataFrame | ResearchDataset):
        dataset = ensure_research_dataset(data)
        return [research.run(dataset) for research in self.researches]
