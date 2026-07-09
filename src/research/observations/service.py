from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class ObservationService:
    signal_pipeline: object

    def build(self, feature_frame: pd.DataFrame) -> pd.DataFrame:
        dataset = self.signal_pipeline.run(feature_frame)
        return dataset.to_frame()
