from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class Feature(ABC):
    """
    Base class for every feature.

    Example
    -------
    feature = ATR(14)
    df = feature.transform(df)
    """

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        ...
