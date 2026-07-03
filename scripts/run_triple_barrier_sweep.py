from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.features.atr import add_atr
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator

CSV_PATH = Path("data/unzipped/xauusd_2015/DAT_ASCII_XAUUSD_M1_2015.csv")
OUTPUT_PATH = Path("results/breakout_triple_barrier_sweep.csv")
OBSERVATION_OUTPUT_PATH = Path("results/breakout_short_observations.csv")

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(CSV_PATH, sep=";", header=None)
df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.set_index("timestamp")

df = add_atr(df, period=14)
df["atr"] = df["atr_14"]

results = []

for direction in [-1, 1]:
    for tp in [1.0]:
        for sl in [1.0]:
            for hold in [5, 10, 20]:
                pipeline = SignalPipeline(
                    signal_generator=BreakoutSignalGenerator(),
                    forward_outcome_generator=TripleBarrierOutcomeGenerator(
                        tp_multiple=tp,
                        sl_multiple=sl,
                        max_holding=hold,
                        trade_direction=direction,
                    ),
                    observation_builder=SignalObservationBuilder(),
                )

                observations = pipeline.run(df).to_frame()

                if (
                    direction == -1
                    and tp == 1.0
                    and sl == 1.0
                    and hold == 10
                ):
                    observations.to_csv(
                        OBSERVATION_OUTPUT_PATH,
                        index=False,
                    )

                if observations.empty:
                    continue

                r = observations["outcome_value"]
                wins = r[r > 0]
                losses = r[r < 0]

                profit_factor = (
                    wins.sum() / abs(losses.sum())
                    if abs(losses.sum()) > 0
                    else None
                )

                results.append(
                    {
                        "direction": direction,
                        "tp": tp,
                        "sl": sl,
                        "hold": hold,
                        "trades": len(r),
                        "win_rate": float((r > 0).mean()),
                        "loss_rate": float((r < 0).mean()),
                        "timeout_rate": float((r == 0).mean()),
                        "mean_r": float(r.mean()),
                        "median_r": float(r.median()),
                        "profit_factor": profit_factor,
                    }
                )

result_df = pd.DataFrame(results).sort_values("mean_r", ascending=False)
result_df.to_csv(OUTPUT_PATH, index=False)

print(result_df.head(20).to_string(index=False))
print()
print(f"Saved to: {OUTPUT_PATH}")
print(f"Saved observations to: {OBSERVATION_OUTPUT_PATH}")
