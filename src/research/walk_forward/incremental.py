from __future__ import annotations

import ast
from array import array
from pathlib import Path

import numpy as np
import pandas as pd

from src.research.walk_forward.artifact_quantile_state import (
    ArtifactQuantileState,
)
from src.research.walk_forward.quantile_state import (
    WalkForwardQuantileState,
)


class IncrementalWalkForward:
    def __init__(
        self,
        collect_outcomes: bool = False,
        parkinson_quantile_state=None,
    ) -> None:
        self.rows: list[dict] = []
        self.collect_outcomes = collect_outcomes
        self._outcomes: list[float] = []
        self.train_atr_values = array(
            "d"
        )
        self.train_range_compression_values = array(
            "d"
        )
        self.train_parkinson_volatility_values = array(
            "d"
        )
        self._atr_quantile_state = WalkForwardQuantileState(
            source_column="atr",
            output_column="atr_regime",
            quantiles=(
                1 / 3,
                2 / 3,
            ),
            labels=(
                "low_atr",
                "mid_atr",
                "high_atr",
            ),
        )
        self._range_compression_quantile_state = (
            WalkForwardQuantileState(
                source_column=(
                    "range_compression_ratio_20"
                ),
                output_column=(
                    "range_compression_regime"
                ),
                quantiles=(
                    1 / 3,
                    2 / 3,
                ),
                labels=(
                    "compressed",
                    "normal",
                    "expanded",
                ),
            )
        )
        self._parkinson_volatility_quantile_state = (
            parkinson_quantile_state
            or self._build_parkinson_quantile_state()
        )

        self.train_start_year: int | None = None
        self.train_end_year: int | None = None

    def _is_parkinson_artifact_state(self) -> bool:
        return isinstance(
            self._parkinson_volatility_quantile_state,
            ArtifactQuantileState,
        )


    def _build_parkinson_quantile_state(
        self,
    ):
        return WalkForwardQuantileState(
            source_column=(
                "parkinson_volatility_20"
            ),
            output_column=(
                "parkinson_volatility_regime"
            ),
            quantiles=(
                1 / 3,
                2 / 3,
            ),
            labels=(
                "low",
                "normal",
                "high",
            ),
        )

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

    def transform_year(
        self,
        year: int,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = self.prepare_observations(
            observations
        )

        return self.transform_prepared_year(
            year=year,
            observations=prepared,
        )

    def transform_and_update_year(
        self,
        year: int,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = self.prepare_observations(
            observations
        )

        transformed = self.transform_prepared_year(
            year=year,
            observations=prepared,
        )

        self._update_training_state(
            year=year,
            prepared=transformed,
        )

        return transformed


    def process_prepared_year(
        self,
        year: int,
        observations: pd.DataFrame,
        candidate_filter: dict[str, object] | None = None,
    ) -> None:
        prepared = self.transform_prepared_year(
            year=year,
            observations=observations,
        )

        self.process_transformed_year(
            year=year,
            observations=prepared,
            candidate_filter=candidate_filter,
        )

        self._update_training_state(
            year=year,
            prepared=prepared,
        )

    def process_transformed_year(
        self,
        year: int,
        observations: pd.DataFrame,
        candidate_filter: dict[str, object] | None = None,
    ) -> None:
        if self.train_end_year is None:
            return

        filtered = self._apply_candidate_filter(
            observations,
            candidate_filter,
        )

        if self.collect_outcomes:
            self._outcomes.extend(
                filtered["outcome_value"]
                .dropna()
                .tolist()
            )

        row = self._summarize(filtered)

        row["train_start_year"] = (
            self.train_start_year
        )
        row["train_end_year"] = (
            self.train_end_year
        )
        row["test_year"] = year

        row.update(
            self._last_transform_metadata
        )

        self.rows.append(row)

    def _update_training_state(
        self,
        year: int,
        prepared: pd.DataFrame,
    ) -> None:
        if prepared.empty:
            if self.train_end_year is not None:
                self.train_end_year = year
            return

        self.train_atr_values.extend(
            prepared["atr"]
            .dropna()
            .tolist()
        )

        if "range_compression_ratio_20" in prepared.columns:
            self.train_range_compression_values.extend(
                prepared[
                    "range_compression_ratio_20"
                ]
                .dropna()
                .tolist()
            )

        if "parkinson_volatility_20" in prepared.columns:
            self.train_parkinson_volatility_values.extend(
                prepared[
                    "parkinson_volatility_20"
                ]
                .dropna()
                .tolist()
            )

        self.train_end_year = year


    def transform_prepared_year(
        self,
        year: int,
        observations: pd.DataFrame,
    ) -> pd.DataFrame:
        prepared = self.prepare_observations(
            observations
        ).copy()

        self._last_transform_metadata = {}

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

            atr_boundaries = (
                self._atr_quantile_state.fit(
                    train_atr_series
                )
            )

            self._last_transform_metadata[
                "q1_atr"
            ] = atr_boundaries[0]

            self._last_transform_metadata[
                "q2_atr"
            ] = atr_boundaries[1]

            prepared = (
                self._atr_quantile_state.transform(
                    prepared
                )
            )

            del train_atr_series
            del train_atr_array

        if (
            self.train_range_compression_values
            and "range_compression_ratio_20"
            in prepared.columns
        ):
            train_range_compression_array = np.frombuffer(
                self.train_range_compression_values,
                dtype=np.float64,
            )

            train_range_compression_series = pd.Series(
                train_range_compression_array,
                copy=False,
            )

            range_compression_boundaries = (
                self._range_compression_quantile_state.fit(
                    train_range_compression_series
                )
            )

            self._last_transform_metadata[
                "q1_range_compression"
            ] = range_compression_boundaries[0]

            self._last_transform_metadata[
                "q2_range_compression"
            ] = range_compression_boundaries[1]

            prepared = (
                self._range_compression_quantile_state.transform(
                    prepared
                )
            )

            del train_range_compression_series
            del train_range_compression_array

        if (
            self.train_parkinson_volatility_values
            and "parkinson_volatility_20"
            in prepared.columns
        ):
            train_parkinson_volatility_array = np.frombuffer(
                self.train_parkinson_volatility_values,
                dtype=np.float64,
            )

            train_parkinson_volatility_series = pd.Series(
                train_parkinson_volatility_array,
                copy=False,
            )

            if self._is_parkinson_artifact_state():
                parkinson_volatility_boundaries = (
                    self._parkinson_volatility_quantile_state.boundaries
                )
            else:
                parkinson_volatility_boundaries = (
                    self._parkinson_volatility_quantile_state.fit(
                        train_parkinson_volatility_series
                    )
                )

            self._last_transform_metadata[
                "q1_parkinson_volatility"
            ] = parkinson_volatility_boundaries[0]

            self._last_transform_metadata[
                "q2_parkinson_volatility"
            ] = parkinson_volatility_boundaries[-1]

            prepared = (
                self._parkinson_volatility_quantile_state.transform(
                    prepared
                )
            )

            del train_parkinson_volatility_series
            del train_parkinson_volatility_array

        return prepared



    def finalize(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)

    def collected_outcomes(self) -> pd.Series:
        return pd.Series(
            self._outcomes,
            dtype=float,
        )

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

            prepared = observations.loc[
                valid_atr_mask
            ]

            normalized_session = prepared[
                "session"
            ].replace(
                {
                    "Asia": "asia",
                    "London": "london",
                    "NewYork": "new_york",
                }
            )

            if (
                valid_atr_mask.all()
                and normalized_session.equals(
                    observations["session"]
                )
            ):
                return observations

            prepared = prepared.copy()
            prepared["session"] = normalized_session

            return prepared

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
