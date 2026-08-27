from __future__ import annotations

from math import fsum, isfinite
from typing import Mapping, Sequence

import numpy as np
import pandas as pd

from src.research.statistics.benjamini_hochberg import BenjaminiHochbergCorrection
from src.research.statistics.exact_paired_sign_flip import ExactPairedSignFlipTest


YEARS = tuple(range(2016, 2026))
SESSION_CANONICALIZATION = {"Asia": "asia", "London": "london", "NewYork": "new_york"}


class EventMaterializer:
    def materialize(
        self, observations: pd.DataFrame, predicates: Mapping[str, object]
    ) -> pd.DataFrame:
        missing = set(predicates) - set(observations.columns)
        if missing:
            raise ValueError(f"missing predicate columns: {sorted(missing)}")
        if "timestamp" not in observations.columns:
            raise ValueError("missing timestamp column")
        mask = pd.Series(True, index=observations.index, dtype=bool)
        for column, raw_value in predicates.items():
            value = (
                SESSION_CANONICALIZATION.get(raw_value, raw_value)
                if column == "session"
                else raw_value
            )
            mask &= observations[column].notna() & observations[column].eq(value)
        return observations.loc[mask].copy()


class ForwardReturnMaterializer:
    def __init__(self, horizon: int = 10) -> None:
        if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon <= 0:
            raise ValueError("horizon must be a positive integer")
        self.horizon = horizon

    def materialize(
        self, event_timestamps: pd.Series, raw_prices: pd.DataFrame
    ) -> pd.DataFrame:
        self._validate_prices(raw_prices)
        prices = raw_prices.reset_index(drop=True).copy()
        prices["timestamp"] = pd.to_datetime(prices["timestamp"])
        positions = pd.Series(prices.index, index=prices["timestamp"])
        rows: list[dict[str, object]] = []
        for raw_timestamp in event_timestamps:
            timestamp = pd.Timestamp(raw_timestamp)
            if timestamp not in positions.index:
                rows.append(self._failure(timestamp, "EVENT_TIMESTAMP_ABSENT"))
                continue
            position = int(positions.loc[timestamp])
            future_position = position + self.horizon
            if future_position >= len(prices):
                rows.append(self._failure(timestamp, "ROW_PLUS_10_UNAVAILABLE"))
                continue
            future_timestamp = prices.at[future_position, "timestamp"]
            required_timestamp = timestamp + pd.Timedelta(minutes=self.horizon)
            if future_timestamp != required_timestamp:
                rows.append(
                    self._failure(
                        timestamp,
                        "ROW_PLUS_10_TIMESTAMP_NOT_EVENT_PLUS_10_MINUTES",
                    )
                )
                continue
            entry = float(prices.at[position, "close"])
            future = float(prices.at[future_position, "close"])
            rows.append({
                "event_timestamp": timestamp,
                "entry_close": entry,
                "future_timestamp": future_timestamp,
                "future_close": future,
                "forward_return": (future - entry) / entry,
                "failure_reason": None,
            })
        return pd.DataFrame(rows)

    @staticmethod
    def _failure(timestamp: pd.Timestamp, reason: str) -> dict[str, object]:
        return {
            "event_timestamp": timestamp,
            "entry_close": None,
            "future_timestamp": None,
            "future_close": None,
            "forward_return": None,
            "failure_reason": reason,
        }

    @staticmethod
    def _validate_prices(raw_prices: pd.DataFrame) -> None:
        missing = {"timestamp", "close"} - set(raw_prices.columns)
        if missing:
            raise ValueError(f"raw prices missing columns: {sorted(missing)}")
        timestamps = pd.to_datetime(raw_prices["timestamp"], errors="raise")
        if timestamps.duplicated().any():
            raise ValueError("raw prices contain duplicate timestamps")
        if not timestamps.is_monotonic_increasing:
            raise ValueError("raw price timestamps are non-monotonic")
        closes = pd.to_numeric(raw_prices["close"], errors="coerce").to_numpy(float)
        if not np.isfinite(closes).all() or (closes == 0.0).any():
            raise ValueError("raw prices require finite nonzero close values")


class AnnualEvidenceEvaluator:
    def evaluate(
        self,
        hypotheses: Sequence[tuple[str, Mapping[int, Sequence[float]]]],
    ) -> list[dict[str, object]]:
        if len(hypotheses) != 11:
            raise ValueError("exactly 11 hypotheses are required")
        rows: list[dict[str, object]] = []
        for hypothesis_id, values_by_year in hypotheses:
            annual_scores: dict[str, float | None] = {}
            event_counts: dict[str, int] = {}
            complete = True
            vector: list[float] = []
            for year in YEARS:
                values = [float(value) for value in values_by_year.get(year, ())]
                if not values or not all(isfinite(value) for value in values):
                    complete = False
                    annual_scores[str(year)] = None
                    event_counts[str(year)] = len(values)
                    continue
                score = fsum(values) / len(values)
                annual_scores[str(year)] = score
                event_counts[str(year)] = len(values)
                vector.append(score)
            if complete:
                sign_flip = ExactPairedSignFlipTest().compute(vector)
                estimand = fsum(vector) / len(vector)
                raw_p_value = sign_flip.p_value
                statistic = sign_flip.statistic
                reason = None
            else:
                estimand = None
                raw_p_value = 1.0
                statistic = None
                reason = "INCOMPLETE_FOLD_EVIDENCE"
            rows.append({
                "hypothesis_id": hypothesis_id,
                "event_counts_by_year": event_counts,
                "annual_scores_2016_2025": annual_scores,
                "supported": complete,
                "evaluable": complete,
                "estimand": estimand,
                "sign_flip_statistic": statistic,
                "raw_p_value": raw_p_value,
                "exclusion_or_failure_reason": reason,
            })
        corrected = BenjaminiHochbergCorrection().correct(
            pd.DataFrame({"raw_p_value": [row["raw_p_value"] for row in rows]}),
            p_value_column="raw_p_value",
            alpha=0.05,
        )
        for index, row in enumerate(rows):
            significant = bool(corrected.at[index, "is_significant"])
            row["adjusted_p_value"] = float(corrected.at[index, "adjusted_p_value"])
            row["bh_significant"] = significant
            estimand = row["estimand"]
            if significant and estimand is not None and estimand > 0:
                direction = "LONG"
            elif significant and estimand is not None and estimand < 0:
                direction = "SHORT"
            else:
                direction = "UNRESOLVED"
            row["direction_disposition"] = direction
        return rows
