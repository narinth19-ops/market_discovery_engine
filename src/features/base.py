from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class Feature(ABC):

    @abstractmethod
    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        ...
