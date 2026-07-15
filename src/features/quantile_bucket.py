from __future__ import annotations

import pandas as pd

from src.features.base import Feature


class QuantileBucketFeature(Feature):
    def __init__(
        self,
        source_column: str,
        output_column: str,
        boundaries: tuple[float, ...],
        labels: tuple[str, ...],
    ):
        if not boundaries:
            raise ValueError("boundaries must not be empty")

        if any(
            left >= right
            for left, right in zip(boundaries, boundaries[1:])
        ):
            raise ValueError("boundaries must be strictly increasing")

        if len(labels) != len(boundaries) + 1:
            raise ValueError(
                "labels must contain exactly one more item than boundaries"
            )

        self.source_column = source_column
        self.output_column = output_column
        self.boundaries = boundaries
        self.labels = labels

    @property
    def name(self) -> str:
        return self.output_column

    @property
    def inputs(self) -> list[str]:
        return [self.source_column]

    @property
    def outputs(self) -> list[str]:
        return [self.output_column]

    @property
    def description(self) -> str:
        return (
            f"Bucket {self.source_column} using fixed ordered boundaries "
            f"into {self.output_column}."
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.source_column not in df.columns:
            raise KeyError(self.source_column)

        out = df.copy()

        bins = [
            float("-inf"),
            *self.boundaries,
            float("inf"),
        ]

        out[self.output_column] = pd.cut(
            out[self.source_column],
            bins=bins,
            labels=self.labels,
            right=True,
            include_lowest=True,
        ).astype("object")

        return out
