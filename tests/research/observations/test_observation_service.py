from __future__ import annotations

import pandas as pd

from src.research.observations.service import ObservationService


class FakePipeline:
    def __init__(self, dataset):
        self.dataset = dataset
        self.called = False

    def run(self, df):
        self.called = True
        return self.dataset


class FakeDataset:
    def __init__(self, frame):
        self.frame = frame

    def to_frame(self):
        return self.frame


def test_observation_service_returns_dataframe():
    frame = pd.DataFrame(
        [
            {
                "session": "London",
                "outcome_value": 1.0,
            }
        ]
    )

    dataset = FakeDataset(frame)

    pipeline = FakePipeline(dataset)

    service = ObservationService(signal_pipeline=pipeline)

    result = service.build(pd.DataFrame())

    assert pipeline.called

    pd.testing.assert_frame_equal(result, frame)
