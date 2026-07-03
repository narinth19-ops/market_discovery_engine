from __future__ import annotations

import pandas as pd

from src.research.signals.dataset import SignalObservationDataset
from src.research.signals.models import ForwardOutcome, SignalEvent
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline


class DummySignalGenerator:
    def generate(self, data: pd.DataFrame):
        return [
            SignalEvent(
                timestamp=data.index[0],
                signal_name="dummy_signal",
                direction=1,
                metadata={"reason": "test"},
            )
        ]


class DummyForwardOutcomeGenerator:
    def generate(self, data: pd.DataFrame, events):
        return [
            ForwardOutcome(
                timestamp=events[0].timestamp,
                value=0.01,
                horizon=1,
                metadata={"source": "dummy"},
            )
        ]


def test_signal_pipeline_returns_observation_dataset():
    data = pd.DataFrame(
        {"close": [100.0, 101.0]},
        index=pd.to_datetime(
            [
                "2024-01-01",
                "2024-01-02",
            ]
        ),
    )

    pipeline = SignalPipeline(
        signal_generator=DummySignalGenerator(),
        forward_outcome_generator=DummyForwardOutcomeGenerator(),
        observation_builder=SignalObservationBuilder(),
    )

    result = pipeline.run(data)

    assert isinstance(result, SignalObservationDataset)
    assert len(result.observations) == 1

    observation = result.observations[0]

    assert observation.event.signal_name == "dummy_signal"
    assert observation.outcome.value == 0.01
