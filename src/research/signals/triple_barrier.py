from __future__ import annotations

import pandas as pd

from src.research.signals.models import ForwardOutcome, SignalEvent
from src.research.signals.outcomes import ForwardOutcomeGenerator


class TripleBarrierOutcomeGenerator(ForwardOutcomeGenerator):
    name = "triple_barrier"

    def __init__(
        self,
        tp_multiple: float,
        sl_multiple: float,
        max_holding: int,
        atr_column: str = "atr",
        trade_direction: int = 1,
    ):
        if tp_multiple <= 0:
            raise ValueError("tp_multiple must be positive")
        if sl_multiple <= 0:
            raise ValueError("sl_multiple must be positive")
        if max_holding <= 0:
            raise ValueError("max_holding must be positive")
        if trade_direction not in {-1, 1}:
            raise ValueError("trade_direction must be -1 or 1")

        self.tp_multiple = tp_multiple
        self.sl_multiple = sl_multiple
        self.max_holding = max_holding
        self.atr_column = atr_column
        self.trade_direction = trade_direction

    def generate(
        self,
        df: pd.DataFrame,
        events: list[SignalEvent],
    ) -> list[ForwardOutcome]:
        required_columns = {"close", "high", "low", self.atr_column}
        missing = required_columns - set(df.columns)

        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")

        if not events:
            return []

        data = df.copy()
        outcomes: list[ForwardOutcome] = []

        for event in events:
            if event.timestamp not in data.index:
                continue

            event_position = data.index.get_loc(event.timestamp)

            if not isinstance(event_position, int):
                continue

            entry_price = float(data.iloc[event_position]["close"])
            atr = float(data.iloc[event_position][self.atr_column])

            if pd.isna(atr) or atr <= 0:
                continue

            if self.trade_direction == 1:
                take_profit = entry_price + (self.tp_multiple * atr)
                stop_loss = entry_price - (self.sl_multiple * atr)
            else:
                take_profit = entry_price - (self.tp_multiple * atr)
                stop_loss = entry_price + (self.sl_multiple * atr)

            outcome_value = 0.0
            exit_reason = "timeout"
            bars_held = 0

            for offset in range(1, self.max_holding + 1):
                current_position = event_position + offset

                if current_position >= len(data):
                    break

                row = data.iloc[current_position]
                high = float(row["high"])
                low = float(row["low"])
                bars_held = offset

                if self.trade_direction == 1:
                    hit_tp = high >= take_profit
                    hit_sl = low <= stop_loss
                else:
                    hit_tp = low <= take_profit
                    hit_sl = high >= stop_loss

                if hit_tp and hit_sl:
                    outcome_value = -1.0
                    exit_reason = "both_hit_assume_sl"
                    break

                if hit_tp:
                    outcome_value = 1.0
                    exit_reason = "take_profit"
                    break

                if hit_sl:
                    outcome_value = -1.0
                    exit_reason = "stop_loss"
                    break

            outcomes.append(
                ForwardOutcome(
                    timestamp=event.timestamp,
                    value=outcome_value,
                    horizon=self.max_holding,
                    metadata={
                        "outcome_type": self.name,
                        "entry_price": entry_price,
                        "atr": atr,
                        "take_profit": take_profit,
                        "stop_loss": stop_loss,
                        "exit_reason": exit_reason,
                        "bars_held": bars_held,
                        "trade_direction": self.trade_direction,
                        "tp_multiple": self.tp_multiple,
                        "sl_multiple": self.sl_multiple,
                    },
                )
            )

        return outcomes
