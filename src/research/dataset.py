from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd


class ResearchDataset(ABC):
    """
    Base abstraction for any dataset used by research modules.

    Research modules should depend on this abstraction instead of
    depending directly on raw pandas DataFrame or signal-specific datasets.
    """

    @abstractmethod
    def to_dataframe(self) -> pd.DataFrame:
        """
        Convert dataset into a pandas DataFrame for statistics and reporting.
        """


@dataclass(frozen=True)
class DataFrameResearchDataset(ResearchDataset):
    """
    ResearchDataset implementation backed by a pandas DataFrame.
    """

    data: pd.DataFrame

    def to_dataframe(self) -> pd.DataFrame:
        return self.data.copy()
