from __future__ import annotations

from abc import abstractmethod

import pandas as pd

from src.features.base import Feature


class BinaryFeature(Feature):
    def __init__(
        self,
        left_column: str,
        right_column: str,
        output_column: str,
    ):
        self.left_column = left_column
        self.right_column = right_column
        self.output_column = output_column

    @property
    def inputs(self) -> list[str]:
        return [self.left_column, self.right_column]

    @property
    def outputs(self) -> list[str]:
        return [self.output_column]

    @property
    def description(self) -> str:
        return (
            f"Binary feature from {self.left_column} "
            f"and {self.right_column}."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        missing = set(self.inputs) - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        result = df.copy()
        result[self.output_column] = self.compute(
            result[self.left_column],
            result[self.right_column],
        )
        return result

    @abstractmethod
    def compute(
        self,
        left: pd.Series,
        right: pd.Series,
    ) -> pd.Series:
        """Compute output series from two input series."""
