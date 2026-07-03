from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Feature(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Unique feature name."""

    @property
    def inputs(self) -> list[str]:
        return []

    @property
    def outputs(self) -> list[str]:
        return []

    @property
    def description(self) -> str:
        return ""

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply feature transformation."""
