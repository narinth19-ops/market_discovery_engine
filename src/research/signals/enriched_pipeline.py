from __future__ import annotations

import pandas as pd

from src.research.signal_filters.enrichment import enrich_observations
from src.research.signals.pipeline import SignalPipeline


class EnrichedSignalPipeline:
    def __init__(self, pipeline: SignalPipeline) -> None:
        self.pipeline = pipeline

    def run(self, data: pd.DataFrame) -> pd.DataFrame:
        observations = self.pipeline.run(data).to_frame()
        return enrich_observations(observations)
