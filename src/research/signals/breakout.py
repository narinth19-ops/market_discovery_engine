from __future__ import annotations

import pandas as pd

from src.research.signals.base import SignalGenerator
from src.research.signals.models import SignalEvent


class BreakoutSignalGenerator(SignalGenerator):
    """
    Simple breakout detector.

    Generates a LONG signal whenever the close price
    exceeds the previous bar's high.
    """

    name = "breakout"

    def generate(
        self,
        df: pd.DataFrame,
    ) -> list[SignalEvent]:

        required = {"close", "high"}

        missing = required - set(df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        data = df.copy()

        data["previous_high"] = data["high"].shift(1)

        signals: list[SignalEvent] = []

        for timestamp, row in data.iterrows():

            previous_high = row["previous_high"]

            if pd.isna(previous_high):
                continue

            if row["close"] > previous_high:
                metadata = {
                    "breakout_level": float(previous_high),
                }

                for column in [
                    "atr",
                    "session",
                    "weekday",
                    "atr_regime",
                    "breakout_strength",
                    "breakout_strength_bucket",
                    "range_compression_ratio_20",
                    "parkinson_volatility_20",
                    "previous_day_high",
                    "previous_day_low",
                    "distance_from_pdh_atr",
                    "distance_from_pdl_atr",
                    "pdh_distance_bucket",
                    "pdl_distance_bucket",
                    "previous_day_high_rejection",
                    "previous_day_low_rejection",
                    "previous_day_high_sweep_distance",
                    "previous_day_low_sweep_distance",
                    "previous_day_high_recovery_distance",
                    "previous_day_low_recovery_distance",
                    "previous_day_high_sweep_distance_bucket",
                    "previous_day_low_sweep_distance_bucket",
                    "previous_day_high_recovery_distance_bucket",
                    "previous_day_low_recovery_distance_bucket",
                ]:
                    if column in row.index:
                        metadata[column] = row[column]

                signals.append(
                    SignalEvent(
                        timestamp=timestamp,
                        signal_name=self.name,
                        direction=1,
                        metadata=metadata,
                    )
                )

        return signals
