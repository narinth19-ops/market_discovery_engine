from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.research.signals.models import SignalObservation


@dataclass(frozen=True)
class SignalObservationDataset:
    """
    Dataset wrapper for signal observations.

    Provides a DataFrame representation so signal research can reuse
    the existing statistics and reporting layers.
    """

    observations: list[SignalObservation]

    def to_frame(self) -> pd.DataFrame:
        records: list[dict[str, Any]] = []

        for observation in self.observations:
            event_metadata = observation.event.metadata or {}
            outcome_metadata = observation.outcome.metadata or {}

            records.append(
                {
                    "timestamp": observation.event.timestamp,
                    "signal_name": observation.event.signal_name,
                    "direction": observation.event.direction,
                    "outcome_value": observation.outcome.value,
                    "horizon": observation.outcome.horizon,
                    "event_metadata": event_metadata,
                    "outcome_metadata": outcome_metadata,
                }
            )

        return pd.DataFrame.from_records(records)
