from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.dataset import ResearchDataset
from src.research.signals.models import SignalObservation


@dataclass(frozen=True)
class SignalObservationDataset(ResearchDataset):
    observations: list[SignalObservation]

    def __len__(self) -> int:
        return len(self.observations)

    def to_frame(self) -> pd.DataFrame:
        rows = []

        for observation in self.observations:
            event_metadata = observation.event.metadata or {}
            outcome_metadata = observation.outcome.metadata or {}

            row = {
                "timestamp": observation.event.timestamp,
                "signal_name": observation.event.signal_name,
                "direction": observation.event.direction,
                "outcome_value": observation.outcome.value,
                "horizon": observation.outcome.horizon,
                "event_metadata": observation.event.metadata,
                "outcome_metadata": observation.outcome.metadata,
            }

            row.update(event_metadata)
            row.update(
                {
                    f"outcome_{key}": value
                    for key, value in outcome_metadata.items()
                }
            )

            rows.append(row)

        return pd.DataFrame(rows)

    def as_dataframe(self) -> pd.DataFrame:
        return self.to_frame()

    def to_dataframe(self) -> pd.DataFrame:
        return self.to_frame()
