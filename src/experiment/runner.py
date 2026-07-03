from __future__ import annotations

import pandas as pd

from src.database.repository import MarketDataRepository
from src.features.pipeline import FeaturePipeline


class ExperimentRunner:
    def __init__(
        self,
        repo: MarketDataRepository,
        feature_pipeline: FeaturePipeline,
    ):
        self.repo = repo
        self.feature_pipeline = feature_pipeline

    def build_dataset(
        self,
        symbol: str,
        timeframe: str,
        start: str | None = None,
        end: str | None = None,
        source: str | None = None,
    ) -> pd.DataFrame:
        bars = self.repo.load_bars(
            symbol=symbol,
            timeframe=timeframe,
            start=start,
            end=end,
            source=source,
        )

        return self.feature_pipeline.transform(bars)
