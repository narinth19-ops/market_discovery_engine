from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

from src.research.signals.models import SignalEvent


class SignalGenerator(ABC):
    """
    Base class for all signal generators.

    A signal generator transforms market data into timestamped signal events.
    """

    name: str

    @abstractmethod
    def generate(self, df: pd.DataFrame) -> list[SignalEvent]:
        """
        Generate signal events from input market data.
        """
