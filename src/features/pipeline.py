from __future__ import annotations

from pathlib import Path

import pandas as pd
import yaml

from src.features.base import Feature
from src.features.errors import FeatureDependencyError
from src.features.registry import create_feature


class FeaturePipeline:
    def __init__(self, features: list[Feature]):
        self.features = features

    @classmethod
    def from_names(cls, names: list[str]) -> "FeaturePipeline":
        features = [create_feature(name) for name in names]
        return cls(features)

    @classmethod
    def from_config(cls, config_path: str | Path) -> "FeaturePipeline":
        path = Path(config_path)

        with path.open("r") as f:
            config = yaml.safe_load(f)

        names = config["features"]

        return cls.from_names(names)

    def _validate_inputs(
        self,
        df: pd.DataFrame,
        feature: Feature,
    ) -> None:
        missing = [
            col for col in feature.inputs
            if col not in df.columns
        ]

        if missing:
            raise FeatureDependencyError(
                f"{feature.name} requires columns {feature.inputs}. "
                f"Missing columns: {missing}"
            )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()

        for feature in self.features:
            self._validate_inputs(out, feature)
            out = feature.transform(out)

        return out
