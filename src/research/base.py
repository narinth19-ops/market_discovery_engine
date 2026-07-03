from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

from src.research.result import ResearchResult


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
        df: pd.DataFrame,
    ) -> ResearchResult:
        """
        Execute hypothesis.
        """
