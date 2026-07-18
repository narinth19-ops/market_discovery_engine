from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.features.quantile_bucket import (
    QuantileBucketFeature,
)
from src.research.artifacts.boundary_store import (
    BoundaryStore,
)


class ArtifactQuantileState:
    def __init__(
        self,
        artifact_path: Path,
        source_column: str,
        output_column: str,
        labels: tuple[str, ...],
    ) -> None:
        self.artifact_path = artifact_path
        self.source_column = source_column
        self.output_column = output_column
        self.labels = labels

        artifact = BoundaryStore().load(
            artifact_path
        )

        self.boundaries = artifact.boundaries

    def transform(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        return QuantileBucketFeature(
            source_column=self.source_column,
            output_column=self.output_column,
            boundaries=self.boundaries,
            labels=self.labels,
        ).transform(df)
