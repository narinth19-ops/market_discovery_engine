from __future__ import annotations

import pandas as pd

from src.research.base import ResearchHypothesis, ensure_research_dataset
from src.research.dataset import ResearchDataset
from src.research.result import ResearchResult
from src.statistics.effect_size import EffectSize
from src.statistics.ttest import TTest


class GroupComparisonResearch(ResearchHypothesis):
    def __init__(
        self,
        name: str,
        group_column: str,
        value_column: str,
        group_a: str,
        group_b: str,
    ):
        self._name = name
        self.group_column = group_column
        self.value_column = value_column
        self.group_a = group_a
        self.group_b = group_b

    @property
    def name(self) -> str:
        return self._name

    def run(self, data: pd.DataFrame | ResearchDataset) -> ResearchResult:
        dataset = ensure_research_dataset(data)
        frame = dataset.to_dataframe()

        if self.group_column not in frame.columns:
            raise ValueError(f"{self.group_column} column is required")

        if self.value_column not in frame.columns:
            raise ValueError(f"{self.value_column} column is required")

        sample_a = frame.loc[
            frame[self.group_column] == self.group_a,
            self.value_column,
        ].dropna()

        sample_b = frame.loc[
            frame[self.group_column] == self.group_b,
            self.value_column,
        ].dropna()

        ttest = TTest.compare(sample_a, sample_b)
        effect = EffectSize.cohen_d(sample_a, sample_b)

        return ResearchResult(
            hypothesis=self.name,
            sample_size=len(sample_a) + len(sample_b),
            statistic=ttest.statistic,
            p_value=ttest.p_value,
            significant=ttest.significant,
            notes=(
                f"{self.group_a}_n={len(sample_a)}, "
                f"{self.group_b}_n={len(sample_b)}, "
                f"cohen_d={effect.cohen_d}"
            ),
        )
