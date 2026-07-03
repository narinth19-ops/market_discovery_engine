from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

from src.research.dataset import DataFrameResearchDataset, ResearchDataset
from src.research.result import ResearchResult


def ensure_research_dataset(
    data: pd.DataFrame | ResearchDataset,
) -> ResearchDataset:
    if isinstance(data, ResearchDataset):
        return data

    if isinstance(data, pd.DataFrame):
        return DataFrameResearchDataset(data)

    raise TypeError("data must be a pandas DataFrame or ResearchDataset")


class ResearchHypothesis(ABC):
    """
    Base class for every research hypothesis.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """
        Human-readable hypothesis name.
        """

    @property
    def description(self) -> str:
        return ""

    @abstractmethod
    def run(
        self,
        data: pd.DataFrame | ResearchDataset,
    ) -> ResearchResult:
        """
        Execute hypothesis.
        """
