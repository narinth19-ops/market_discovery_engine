from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import gc
import pandas as pd

from src.features.atr import add_atr
from src.research.candidate import Candidate
from src.research.candidate.defaults import create_static_candidate_source
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator
from src.research.walk_forward.incremental import IncrementalWalkForward

DATA_ROOT = Path("data/unzipped")
RESULTS_DIR = Path("results")
OUTPUT_PATH = RESULTS_DIR / "multi_year_walk_forward_summary.csv"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_year_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", header=None)
    df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.set_index("timestamp")

    df = add_atr(df, period=14)
    df["atr"] = df["atr_14"]

    return df


def build_pipeline() -> SignalPipeline:
    return SignalPipeline(
        signal_generator=BreakoutSignalGenerator(),
        forward_outcome_generator=TripleBarrierOutcomeGenerator(
            tp_multiple=1.0,
            sl_multiple=1.0,
            max_holding=10,
            trade_direction=-1,
        ),
        observation_builder=SignalObservationBuilder(),
    )


def build_candidate_source():
    candidates = [
        Candidate(
            name="all",
            filters={},
        )
    ]

    return create_static_candidate_source(candidates)


csv_files = sorted(DATA_ROOT.glob("xauusd_*/DAT_ASCII_XAUUSD_M1_*.csv"))

if not csv_files:
    raise FileNotFoundError(
        "No yearly XAUUSD CSV files found under data/unzipped/xauusd_*/"
    )

candidate_source = build_candidate_source()

for candidate in candidate_source.get_candidates():
    print(f"Evaluating candidate: {candidate.name}")

    engine = IncrementalWalkForward()

    for csv_path in csv_files:
        year = int(csv_path.stem.split("_")[-1])
        print(f"Processing {year}: {csv_path}")

        df = load_year_csv(csv_path)
        pipeline = build_pipeline()

        observations = pipeline.run(df).to_frame()

        if candidate.filters:
            for column, value in candidate.filters.items():
                if column not in observations.columns:
                    raise KeyError(f"Missing candidate filter column: {column}")

                observations = observations.loc[
                    observations[column] == value
                ].copy()

        engine.process_year(
            year=year,
            observations=observations,
        )

        del df
        del observations
        del pipeline
        gc.collect()

    summary = engine.finalize()
    summary["candidate"] = candidate.name

    summary.to_csv(OUTPUT_PATH, index=False)

    print(summary.to_string(index=False))
    print()
    print(f"Saved summary to: {OUTPUT_PATH}")
