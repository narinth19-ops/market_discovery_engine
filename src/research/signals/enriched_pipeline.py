from __future__ import annotations

import pandas as pd

from src.research.signals.observation_feature_extractor import (
    ObservationFeatureExtractor,
)
from src.research.signals.pipeline import SignalPipeline


class EnrichedSignalPipeline:
    def __init__(
        self,
        pipeline: SignalPipeline,
        extractor: ObservationFeatureExtractor | None = None,
    ) -> None:
        self.pipeline = pipeline
        self.extractor = extractor or ObservationFeatureExtractor()

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        observations = self.pipeline.run(data)
        frame = observations.to_frame()
        return self.extractor.transform(frame)
