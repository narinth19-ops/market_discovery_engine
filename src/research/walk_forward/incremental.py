from __future__ import annotations

import ast
from array import array

import numpy as np
import pandas as pd

from src.features.quantile_boundary_estimator import (
    QuantileBoundaryEstimator,
)
from src.features.quantile_bucket import QuantileBucketFeature


class IncrementalWalkForward:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.train_atr_values = array(
            "d"
        )
        self._atr_boundary_estimator = QuantileBoundaryEstimator(
            quantiles=(
                1 / 3,
                2 / 3,
            ),
        )
        self.train_start_year: int | None = None
        self.train_end_year: int | None = None

    def process_year(
        self,
        year: int,
        observations: pd.DataFrame,
        candidate_filter: dict[str, object] | None = None,
    ) -> None:
        prepared = self.prepare_observations(
            observations
        )

        self.process_prepared_year(
            year=year,
            observations=prepared,
            candidate_filter=candidate_filter,
        )

    def process_prepared_year(
        self,
        year: int,
        observations: pd.DataFrame,
        candidate_filter: dict[str, object] | None = None,
    ) -> None:
        prepared = observations

        if self.train_start_year is None:
            self.train_start_year = year

        if self.train_atr_values:
            train_atr_array = np.frombuffer(
                self.train_atr_values,
                dtype=np.float64,
            )

            train_atr_series = pd.Series(
                train_atr_array,
                copy=False,
            )

            try:
                q1, q2 = self._atr_boundary_estimator.fit(
                    train_atr_series
                )
            except ValueError as error:
                if str(error) != (
                    "estimated boundaries must be strictly increasing"
                ):
                    raise

                q1, q2 = (
                    float(value)
                    for value in train_atr_series.quantile(
                        [
                            1 / 3,
                            2 / 3,
                        ]
                    ).tolist()
                )

            del train_atr_series
            del train_atr_array

            if q1 == q2:
                prepared = QuantileBucketFeature(
                    source_column="atr",
                    output_column="atr_regime",
                    boundaries=(
                        q1,
                    ),
                    labels=(
                        "low_atr",
                        "high_atr",
                    ),
                ).transform(prepared)
            else:
                prepared = QuantileBucketFeature(
                    source_column="atr",
                    output_column="atr_regime",
                    boundaries=(
                        q1,
                        q2,
                    ),
                    labels=(
                        "low_atr",
                        "mid_atr",
                        "high_atr",
                    ),
                ).transform(prepared)

            filtered = self._apply_candidate_filter(
                prepared,
                candidate_filter,
            )

            row = self._summarize(filtered)

            row["train_start_year"] = (
                self.train_start_year
            )
            row["train_end_year"] = (
                self.train_end_year
            )
            row["test_year"] = year
            row["q1_atr"] = q1
            row["q2_atr"] = q2

            self.rows.append(row)

        current_atr_values = prepared["atr"].tolist()

        self.train_atr_values.extend(
            current_atr_values
        )

        self.train_end_year = year

    def finalize(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)

    def _apply_candidate_filter(
        self,
        observations: pd.DataFrame,
        candidate_filter: dict[str, object] | None,
    ) -> pd.DataFrame:
        if not candidate_filter:
            return observations

        mask = pd.Series(
            True,
            index=observations.index,
        )

        for column, value in candidate_filter.items():
            normalized_value = self._normalize_filter_value(
                column,
                value,
            )

            mask &= observations[column].eq(
                normalized_value
            )

        return observations.loc[mask]

    def _normalize_filter_value(
        self,
        column: str,
        value: object,
    ) -> object:
        if column == "session" and isinstance(value, str):
            return {
                "Asia": "asia",
                "London": "london",
                "NewYork": "new_york",
            }.get(value, value)

        if column == "atr_regime" and isinstance(value, str):
            return {
                "low": "low_atr",
                "mid": "mid_atr",
                "high": "high_atr",
            }.get(value, value)

        return value

    @classmethod
    def prepare_observations(
        cls,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared_columns = {
            "atr",
            "session",
            "weekday",
        }

        if prepared_columns.issubset(
            observations.columns
        ):
            valid_atr_mask = observations[
                "atr"
            ].notna()

            if valid_atr_mask.all():
                return observations

            return observations.loc[
                valid_atr_mask
            ].copy()

        df = observations.copy()

        df["entry_time"] = pd.to_datetime(
            df["timestamp"]
        )

        df["weekday"] = (
            df["entry_time"].dt.day_name()
        )

        hour = df["entry_time"].dt.hour

        df["session"] = "other"

        df.loc[
            (hour >= 0) & (hour < 8),
            "session",
        ] = "asia"

        df.loc[
            (hour >= 8) & (hour < 13),
            "session",
        ] = "london"

        df.loc[
            (hour >= 13) & (hour < 22),
            "session",
        ] = "new_york"

        df["atr"] = df["outcome_metadata"].apply(
            cls._extract_atr
        )

        return df.dropna(
            subset=["atr"]
        )

    @staticmethod
    def _extract_atr(
        metadata: object,
    ) -> float | None:
        if isinstance(metadata, dict):
            return metadata.get("atr")

        if isinstance(metadata, str):
            try:
                parsed = ast.literal_eval(
                    metadata
                )
            except (ValueError, SyntaxError):
                return None

            if isinstance(parsed, dict):
                return parsed.get("atr")

        return None

    def _summarize(
        self,
        group: pd.DataFrame,
    ) -> dict:
        r = group["outcome_value"]

        wins = r[r > 0]
        losses = r[r < 0]

        gross_profit = wins.sum()
        gross_loss = abs(
            losses.sum()
        )

        return {
            "count": len(group),
            "mean_r": (
                r.mean()
                if len(group)
                else None
            ),
            "median_r": (
                r.median()
                if len(group)
                else None
            ),
            "win_rate": (
                (r > 0).mean()
                if len(group)
                else None
            ),
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "profit_factor": (
                gross_profit / gross_loss
                if gross_loss > 0
                else None
            ),
        }
