from __future__ import annotations

import ast

import pandas as pd


class IncrementalWalkForward:
    def __init__(self) -> None:
        self.rows: list[dict] = []
        self.train_atr_values: list[float] = []
        self.train_start_year: int | None = None
        self.train_end_year: int | None = None

    def process_year(
        self,
        year: int,
        observations: pd.DataFrame,
    ) -> None:
        enriched = self._enrich(observations)

        if self.train_start_year is None:
            self.train_start_year = year

        if self.train_atr_values:
            q1 = pd.Series(self.train_atr_values).quantile(1 / 3)
            q2 = pd.Series(self.train_atr_values).quantile(2 / 3)

            enriched["atr_regime"] = enriched["atr"].apply(
                lambda value: self._atr_regime(value, q1, q2)
            )

            base = enriched[
                (enriched["session"] == "asia")
                & (enriched["weekday"] == "Monday")
            ]

            candidates = {
                "asia_monday_all_atr": base,
                "asia_monday_mid_atr": base[base["atr_regime"] == "mid_atr"],
                "asia_monday_high_atr": base[base["atr_regime"] == "high_atr"],
                "asia_monday_mid_or_high_atr": base[
                    base["atr_regime"].isin(["mid_atr", "high_atr"])
                ],
            }

            for name, group in candidates.items():
                row = self._summarize(group)
                row["candidate"] = name
                row["train_start_year"] = self.train_start_year
                row["train_end_year"] = self.train_end_year
                row["test_year"] = year
                row["q1_atr"] = q1
                row["q2_atr"] = q2
                self.rows.append(row)

        self.train_atr_values.extend(enriched["atr"].tolist())
        self.train_end_year = year

    def finalize(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows)

    def _enrich(self, observations: pd.DataFrame) -> pd.DataFrame:
        df = observations.copy()

        df["entry_time"] = pd.to_datetime(df["timestamp"])
        df["weekday"] = df["entry_time"].dt.day_name()

        hour = df["entry_time"].dt.hour

        df["session"] = "other"
        df.loc[(hour >= 0) & (hour < 8), "session"] = "asia"
        df.loc[(hour >= 8) & (hour < 13), "session"] = "london"
        df.loc[(hour >= 13) & (hour < 22), "session"] = "new_york"

        df["atr"] = df["outcome_metadata"].apply(self._extract_atr)

        return df.dropna(subset=["atr"])

    def _extract_atr(self, metadata: object) -> float | None:
        if isinstance(metadata, dict):
            return metadata.get("atr")

        if isinstance(metadata, str):
            try:
                parsed = ast.literal_eval(metadata)
            except (ValueError, SyntaxError):
                return None

            if isinstance(parsed, dict):
                return parsed.get("atr")

        return None

    def _atr_regime(self, value: float, q1: float, q2: float) -> str:
        if value <= q1:
            return "low_atr"

        if value <= q2:
            return "mid_atr"

        return "high_atr"

    def _summarize(self, group: pd.DataFrame) -> dict:
        r = group["outcome_value"]

        wins = r[r > 0]
        losses = r[r < 0]

        gross_profit = wins.sum()
        gross_loss = abs(losses.sum())

        return {
            "count": len(group),
            "mean_r": r.mean() if len(group) else None,
            "median_r": r.median() if len(group) else None,
            "win_rate": (r > 0).mean() if len(group) else None,
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "profit_factor": gross_profit / gross_loss if gross_loss > 0 else None,
        }
