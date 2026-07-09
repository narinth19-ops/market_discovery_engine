from pathlib import Path
import sys
import gc

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.features.atr import add_atr
from src.research.candidate.config import CandidateDiscoveryConfigLoader
from src.research.candidate.defaults import create_discovery_candidate_source
from src.research.candidate.filters import CandidateFilter
from src.research.candidate.ranking import CandidateRanker
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.enriched_pipeline import EnrichedSignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator
from src.research.walk_forward.incremental import IncrementalWalkForward

DATA_ROOT = Path("data/unzipped")
CACHE_DIR = Path("data/cache/observations")
CONFIG_PATH = Path("configs/research/candidate_discovery.yaml")
RESULTS_DIR = Path("results")
OUTPUT_PATH = RESULTS_DIR / "candidate_discovery_walk_forward.csv"
RANKING_OUTPUT_PATH = RESULTS_DIR / "candidate_discovery_ranking.csv"

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def load_year_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", header=None)
    df.columns = ["timestamp", "open", "high", "low", "close", "volume"]
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.set_index("timestamp")

    df = add_atr(df, period=14)
    df["atr"] = df["atr_14"]

    hour = df.index.hour

    df["session"] = "other"
    df.loc[(hour >= 0) & (hour < 8), "session"] = "Asia"
    df.loc[(hour >= 8) & (hour < 13), "session"] = "London"
    df.loc[(hour >= 13) & (hour < 21), "session"] = "NewYork"

    df["weekday"] = df.index.day_name()

    df["atr_regime"] = pd.qcut(
        df["atr"],
        q=3,
        labels=["low", "medium", "high"],
        duplicates="drop",
    ).astype(str)

    df["previous_high"] = df["high"].shift(1)
    df["breakout_strength"] = (df["close"] - df["previous_high"]) / df["atr"]

    df["breakout_strength_bucket"] = pd.qcut(
        df["breakout_strength"],
        q=4,
        labels=["Q1", "Q2", "Q3", "Q4"],
        duplicates="drop",
    ).astype(str)

    return df


def build_pipeline() -> EnrichedSignalPipeline:
    return EnrichedSignalPipeline(
        SignalPipeline(
            signal_generator=BreakoutSignalGenerator(),
            forward_outcome_generator=TripleBarrierOutcomeGenerator(
                tp_multiple=1.0,
                sl_multiple=1.0,
                max_holding=10,
                trade_direction=-1,
            ),
            observation_builder=SignalObservationBuilder(),
        )
    )


def load_candidate_source():
    config = CandidateDiscoveryConfigLoader().load(CONFIG_PATH)

    return create_discovery_candidate_source(
        dimensions=config.dimensions,
        include_single_dimension=config.include_single_dimension,
        max_depth=config.max_depth,
    )


def discover_cache_files() -> list[Path]:
    cache_files = sorted(CACHE_DIR.glob("observations_*.parquet"))

    if not cache_files:
        raise FileNotFoundError(
            f"No observation cache files found under {CACHE_DIR}. "
            "Run: python scripts/build_observation_cache.py"
        )

    return cache_files


def extract_year(cache_path: Path) -> int:
    return int(cache_path.stem.split("_")[-1])


def load_observations(cache_path: Path) -> pd.DataFrame:
    return pd.read_parquet(cache_path)


def main() -> None:
    cache_files = discover_cache_files()

    candidate_source = load_candidate_source()
    candidates = candidate_source.get_candidates()
    candidate_filter = CandidateFilter()

    print(f"Loaded {len(candidates)} candidates")
    print(f"Loaded {len(cache_files)} observation cache files")

    all_summaries = []

    for index, candidate in enumerate(candidates, start=1):
        print(f"[{index}/{len(candidates)}] Evaluating candidate: {candidate.name}")

        engine = IncrementalWalkForward()

        for cache_path in cache_files:
            year = extract_year(cache_path)
            print(f"  Loading cache {year}")

            observations = load_observations(cache_path)

            filtered_observations = candidate_filter.apply(
                observations,
                candidate.filters,
            )

            engine.process_year(
                year=year,
                observations=filtered_observations,
            )

            del observations
            del filtered_observations
            gc.collect()

        summary = engine.finalize()
        summary["candidate"] = candidate.name

        all_summaries.append(summary)

        del engine
        gc.collect()

    final_summary = pd.concat(all_summaries, ignore_index=True)

    sort_columns = [
        column
        for column in ["profit_factor", "mean_r", "count"]
        if column in final_summary.columns
    ]

    if sort_columns:
        final_summary = final_summary.sort_values(
            by=sort_columns,
            ascending=False,
        )

    final_summary.to_csv(OUTPUT_PATH, index=False)

    ranking = CandidateRanker().rank_frame(final_summary)
    ranking.to_csv(RANKING_OUTPUT_PATH, index=False)

    print()
    print(final_summary.head(30).to_string(index=False))
    print()
    print(f"Saved discovery results to: {OUTPUT_PATH}")
    print(f"Saved ranking results to: {RANKING_OUTPUT_PATH}")


if __name__ == "__main__":
    main()
