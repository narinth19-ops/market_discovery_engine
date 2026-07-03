from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd

from src.research.signals.models import ForwardOutcome, SignalEvent


class ForwardOutcomeGenerator(ABC):
    """
    Base class for forward outcome generators.

    An outcome generator transforms signal events into forward-looking
    outcomes such as forward returns, MFE, MAE, holding-period results,
    or triple-barrier results.
    """

    name: str

    @abstractmethod
    def generate(
        self,
        df: pd.DataFrame,
        events: list[SignalEvent],
    ) -> list[ForwardOutcome]:
        """
        Generate forward outcomes for signal events.
        """
