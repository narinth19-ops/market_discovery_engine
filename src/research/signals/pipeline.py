from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.signals.base import SignalGenerator
from src.research.signals.dataset import SignalObservationDataset
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.outcomes import ForwardOutcomeGenerator


@dataclass(frozen=True)
class SignalPipeline:
    signal_generator: SignalGenerator
    forward_outcome_generator: ForwardOutcomeGenerator
    observation_builder: SignalObservationBuilder

    def run(self, data: pd.DataFrame) -> SignalObservationDataset:
        events = self.signal_generator.generate(data)
        outcomes = self.forward_outcome_generator.generate(data, events)

        observations = self.observation_builder.build(
            events=events,
            outcomes=outcomes,
        )

        return SignalObservationDataset(observations)
