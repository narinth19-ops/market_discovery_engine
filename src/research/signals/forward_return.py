from __future__ import annotations

import pandas as pd

from src.research.signals.models import ForwardOutcome, SignalEvent
from src.research.signals.outcomes import ForwardOutcomeGenerator


class ForwardReturnOutcomeGenerator(ForwardOutcomeGenerator):
    name = "forward_return"

    def __init__(self, horizon: int):
        if horizon <= 0:
            raise ValueError("horizon must be positive")

        self.horizon = horizon

    def generate(
        self,
        df: pd.DataFrame,
        events: list[SignalEvent],
    ) -> list[ForwardOutcome]:
        if "close" not in df.columns:
            raise ValueError("close column is required")

        if not events:
            return []

        data = df.copy()
        outcomes: list[ForwardOutcome] = []

        for event in events:
            if event.timestamp not in data.index:
                continue

            event_position = data.index.get_loc(event.timestamp)

            if not isinstance(event_position, int):
                continue

            outcome_position = event_position + self.horizon

            if outcome_position >= len(data):
                continue

            entry_close = data.iloc[event_position]["close"]
            future_close = data.iloc[outcome_position]["close"]

            value = (future_close - entry_close) / entry_close

            outcomes.append(
                ForwardOutcome(
                    timestamp=event.timestamp,
                    value=float(value),
                    horizon=self.horizon,
                    metadata={
                        "outcome_type": self.name,
                        "entry_close": float(entry_close),
                        "future_close": float(future_close),
                    },
                )
            )

        return outcomes
