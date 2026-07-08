from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import gc
import pandas as pd

from src.features.pipeline import FeaturePipeline
from src.research.candidate.builder import CandidateBuilder
from src.research.candidate.config import CandidateDiscoveryConfigLoader
from src.research.candidate.generator import CandidateGenerator
from src.research.candidate.registry import CandidateDimensionRegistry
from src.research.candidate.source import DiscoveryCandidateSource
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator
from src.research.walk_forward.incremental import IncrementalWalkForward

DATA_ROOT = Path("data/unzipped")
RESULTS_DIR = Path("results")
FEATURE_CONFIG_PATH = Path("configs/features.yaml")
CANDIDATE_CONFIG_PATH = Path("configs/research/candidate_discovery.yaml")
OUTPUT_PATH = RESULTS_DIR / "multi_year_walk_forward_summary.csv"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_year_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", header=None)
    df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.set_index("timestamp")

    feature_pipeline = FeaturePipeline.from_config(FEATURE_CONFIG_PATH)
    df = feature_pipeline.transform(df)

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


def add_candidate_filter_columns(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    hour = out.index.hour

    out["session"] = "Other"
    out.loc[(hour >= 0) & (hour < 8), "session"] = "Asia"
    out.loc[(hour >= 8) & (hour < 16), "session"] = "London"
    out.loc[(hour >= 16) & (hour < 24), "session"] = "NewYork"

    out["weekday"] = out.index.day_name()

    q1 = out["atr_14"].quantile(1 / 3)
    q2 = out["atr_14"].quantile(2 / 3)

    out["atr_regime"] = "mid"
    out.loc[out["atr_14"] <= q1, "atr_regime"] = "low"
    out.loc[out["atr_14"] > q2, "atr_regime"] = "high"

    return out


def build_candidate_source() -> DiscoveryCandidateSource:
    config = CandidateDiscoveryConfigLoader().load(CANDIDATE_CONFIG_PATH)

    registry = CandidateDimensionRegistry()

    for name, values in config.dimensions.items():
        registry.register(name, values)

    builder = CandidateBuilder(
        registry=registry,
        generator=CandidateGenerator(),
    )

    return DiscoveryCandidateSource(
        builder=builder,
        include_single_dimension=config.include_single_dimension,
        max_depth=config.max_depth,
    )


csv_files = sorted(DATA_ROOT.glob("xauusd_*/DAT_ASCII_XAUUSD_M1_*.csv"))

if not csv_files:
    raise FileNotFoundError(
        "No yearly XAUUSD CSV files found under data/unzipped/xauusd_*/"
    )

candidate_source = build_candidate_source()
all_summaries = []

for candidate in candidate_source.get_candidates():
    print(f"Evaluating candidate: {candidate.name}")

    engine = IncrementalWalkForward()

    for csv_path in csv_files:
        year = int(csv_path.stem.split("_")[-1])
        print(f"Processing {year}: {csv_path}")

        df = load_year_csv(csv_path)
        df = add_candidate_filter_columns(df)

        pipeline = build_pipeline()

        filtered_df = df.copy()

        for column, value in candidate.filters.items():
            if column not in filtered_df.columns:
                raise KeyError(f"Missing candidate filter column: {column}")

            filtered_df = filtered_df.loc[
                filtered_df[column] == value
            ].copy()

        observations = pipeline.run(filtered_df).to_frame()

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
    all_summaries.append(summary)

    print(summary.to_string(index=False))
    print()

final_summary = pd.concat(all_summaries, ignore_index=True)
final_summary.to_csv(OUTPUT_PATH, index=False)

print(f"Saved summary to: {OUTPUT_PATH}")
