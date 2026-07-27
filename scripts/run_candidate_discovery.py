from pathlib import Path
import sys
import gc
import csv
from time import perf_counter

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.features.atr import add_atr
from src.features.pipeline import FeaturePipeline
from src.features.previous_day_levels import add_previous_day_levels
from src.research.candidate.config import CandidateDiscoveryConfigLoader
from src.research.candidate.defaults import (
    create_discovery_candidate_source,
    signal_filters_to_base_filters,
)
from src.research.candidate.filters import CandidateFilter
from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)
from src.research.candidate.candidate_prefix_mask_state import (
    CandidatePrefixMaskState,
)
from src.research.candidate.ranking import CandidateRanker
from src.research.candidate.forward_report import (
    CandidateForwardReporter,
)
from src.research.candidate.interaction_survival_analyzer import (
    InteractionSurvivalAnalyzer,
)
from src.research.candidate.interaction_survival_report import (
    InteractionSurvivalReport,
)
from src.research.reporting.feature_summary import CandidateFeatureSummary
from src.research.reporting.feature_importance import FeatureImportanceReport
from src.research.signals.breakout import BreakoutSignalGenerator
from src.research.signals.observation_builder import SignalObservationBuilder
from src.research.signals.pipeline import SignalPipeline
from src.research.signals.enriched_pipeline import EnrichedSignalPipeline
from src.research.signals.triple_barrier import TripleBarrierOutcomeGenerator

from src.research.signal_filters.builtin import (
    create_default_registry,
)
from src.research.signal_filters.builder import (
    SignalFilterBuilder,
)
from src.research.walk_forward.incremental import IncrementalWalkForward
from src.research.observations.repository import ObservationCacheRepository
from src.research.observations.schema import WALK_FORWARD_REGIME_COLUMNS
from src.research.policy.forward_years import (
    PARTIAL_FORWARD_YEARS,
)

DATA_ROOT = Path("data/unzipped")
FEATURE_CONFIG_PATH = Path("configs/features.yaml")
CACHE_DIR = Path("data/cache/observations")
CONFIG_PATH = Path("configs/research/candidate_discovery.yaml")

RESULTS_DIR = Path("results")
OUTPUT_PATH = RESULTS_DIR / "candidate_discovery_walk_forward.csv"
SUMMARY_STREAM_PATH = RESULTS_DIR / ".candidate_discovery_summaries.csv"
TIMING_OUTPUT_PATH = RESULTS_DIR / "candidate_discovery_timing.csv"
RANKING_OUTPUT_PATH = RESULTS_DIR / "candidate_discovery_ranking.csv"
FORWARD_REPORT_OUTPUT_PATH = (
    RESULTS_DIR
    / "candidate_discovery_forward_report.csv"
)
FEATURE_SUMMARY_OUTPUT_PATH = RESULTS_DIR / "candidate_feature_summary.csv"
FEATURE_IMPORTANCE_OUTPUT_PATH = (
    RESULTS_DIR / "candidate_feature_importance.csv"
)
INTERACTION_SURVIVAL_OUTPUT_PATH = (
    RESULTS_DIR / "interaction_survival_report.csv"
)
EXCLUSION_OUTPUT_PATH = (
    RESULTS_DIR / "candidate_discovery_exclusions.csv"
)

CANDIDATE_BATCH_SIZE = 5

RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def split_candidate_filters(
    filters: dict[str, object],
) -> tuple[dict[str, object], dict[str, object]]:
    walk_forward_filters = {
        key: value
        for key, value in filters.items()
        if key in WALK_FORWARD_REGIME_COLUMNS
    }

    static_filters = {
        key: value
        for key, value in filters.items()
        if key not in WALK_FORWARD_REGIME_COLUMNS
    }

    return (
        static_filters,
        walk_forward_filters,
    )


def load_year_csv(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, sep=";", header=None)
    df.columns = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
    ]

    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.set_index("timestamp")

    feature_pipeline = FeaturePipeline.from_config(
        FEATURE_CONFIG_PATH
    )

    df = feature_pipeline.transform(df)

    df["atr"] = df["atr_14"]

    hour = df.index.hour

    df["session"] = "other"
    df.loc[(hour >= 0) & (hour < 8), "session"] = "Asia"
    df.loc[(hour >= 8) & (hour < 13), "session"] = "London"
    df.loc[(hour >= 13) & (hour < 21), "session"] = "NewYork"

    df["weekday"] = df.index.day_name()

    try:
        df["atr_regime"] = pd.qcut(
            df["atr"],
            q=3,
            labels=["low", "medium", "high"],
            duplicates="drop",
        ).astype(str)
    except ValueError:
        df["atr_regime"] = "unknown"

    return df


def build_signal_filter(
    config: dict | None,
):
    if config is None:
        return None

    registry = create_default_registry()

    builder = SignalFilterBuilder(
        registry=registry,
    )

    return builder.build(config)


def build_pipeline(
    signal_filter_config: dict | None = None,
) -> EnrichedSignalPipeline:

    signal_filter = build_signal_filter(
        signal_filter_config,
    )

    return EnrichedSignalPipeline(
        SignalPipeline(
            signal_generator=BreakoutSignalGenerator(),
            signal_filter=signal_filter,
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

    base_filters = signal_filters_to_base_filters(
        config.signal_filters,
    )

    return create_discovery_candidate_source(
        dimensions=config.dimensions,
        include_single_dimension=config.include_single_dimension,
        max_depth=config.max_depth,
        base_filters=base_filters,
    )


def iter_observation_cache():
    try:
        yield from ObservationCacheRepository(
            CACHE_DIR
        ).iter_years()
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"{exc}. Run: python scripts/build_observation_cache.py"
        ) from exc



def append_summary_csv(
    summary: pd.DataFrame,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_exists = output_path.exists()

    summary.to_csv(
        output_path,
        mode="a",
        header=not file_exists,
        index=False,
    )


def load_summary_csv(
    input_path: Path,
) -> pd.DataFrame:
    return pd.read_csv(input_path)



def append_candidate_timing_csv(
    record: dict[str, object],
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    file_exists = output_path.exists()

    pd.DataFrame(
        [record]
    ).to_csv(
        output_path,
        mode="a",
        header=not file_exists,
        index=False,
    )


def initialize_candidate_exclusion_csv(
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=[
                "candidate",
                "reason",
            ],
        )
        writer.writeheader()


def append_candidate_exclusion_csv(
    *,
    candidate: str,
    reason: str,
    output_path: Path,
) -> None:
    with output_path.open(
        "a",
        encoding="utf-8",
        newline="",
    ) as output_file:
        writer = csv.DictWriter(
            output_file,
            fieldnames=[
                "candidate",
                "reason",
            ],
        )
        writer.writerow(
            {
                "candidate": candidate,
                "reason": reason,
            }
        )


def build_candidate_timing_record(
    candidate: str,
    filter_seconds: float,
    process_seconds: float,
    finalize_seconds: float,
) -> dict[str, object]:
    return {
        "candidate": candidate,
        "filter_seconds": filter_seconds,
        "process_seconds": process_seconds,
        "finalize_seconds": finalize_seconds,
        "total_seconds": (
            filter_seconds
            + process_seconds
            + finalize_seconds
        ),
    }


def process_candidate_year(
    *,
    engine: IncrementalWalkForward,
    year: int,
    observations: pd.DataFrame,
    candidate_filter: dict[str, object] | None = None,
) -> None:
    if not candidate_filter:
        engine.process_year(
            year=year,
            observations=observations,
        )
    else:
        engine.process_year(
            year=year,
            observations=observations,
            candidate_filter=candidate_filter,
        )


def run_candidate_discovery(
    *,
    candidate_source,
    output_path: Path,
    summary_stream_path: Path,
    timing_output_path: Path,
    ranking_output_path: Path,
    forward_report_output_path: Path,
    feature_summary_output_path: Path,
    feature_importance_output_path: Path,
    interaction_survival_output_path: Path,
    exclusion_output_path: Path,
) -> None:
    candidates = candidate_source.get_candidates()
    candidate_filter = CandidateFilter()

    observation_cache_file_count = len(
        ObservationCacheRepository(
            CACHE_DIR
        ).cache_files()
    )

    print(f"Loaded {len(candidates)} candidates")

    summary_stream_path.unlink(
        missing_ok=True,
    )
    timing_output_path.unlink(
        missing_ok=True,
    )
    initialize_candidate_exclusion_csv(
        exclusion_output_path
    )

    for batch_start in range(
        0,
        len(candidates),
        CANDIDATE_BATCH_SIZE,
    ):
        batch = candidates[
            batch_start:
            batch_start + CANDIDATE_BATCH_SIZE
        ]

        engines = {
            candidate.name: IncrementalWalkForward()
            for candidate in batch
        }
        filter_seconds_by_candidate = {
            candidate.name: 0.0
            for candidate in batch
        }
        process_seconds_by_candidate = {
            candidate.name: 0.0
            for candidate in batch
        }

        for year, observations in iter_observation_cache():
            print(f"  Filtering cache {year}")

            mask_index = CandidateMaskIndex(
                observations
            )
            prefix_mask_state = (
                CandidatePrefixMaskState()
            )

            for offset, candidate in enumerate(
                batch,
                start=batch_start + 1,
            ):

                filter_started = perf_counter()

                static_filters, walk_forward_filters = (
                    split_candidate_filters(
                        dict(candidate.filters)
                    )
                )

                filtered_observations = (
                    candidate_filter.apply(
                        observations,
                        static_filters,
                        mask_index=mask_index,
                        prefix_mask_state=(
                            prefix_mask_state
                        ),
                    )
                )

                filter_seconds_by_candidate[
                    candidate.name
                ] += (
                    perf_counter()
                    - filter_started
                )

                process_started = perf_counter()

                process_candidate_year(
                    engine=engines[candidate.name],
                    year=year,
                    observations=filtered_observations,
                    candidate_filter=walk_forward_filters,
                )

                process_seconds_by_candidate[
                    candidate.name
                ] += (
                    perf_counter()
                    - process_started
                )

                del filtered_observations

            del prefix_mask_state
            del mask_index
            del observations
            gc.collect()

        for candidate in batch:
            engine = engines[candidate.name]

            finalize_started = perf_counter()

            summary = engine.finalize()


            finalize_seconds = (
                perf_counter()
                - finalize_started
            )

            if summary.empty:
                append_candidate_exclusion_csv(
                    candidate=candidate.name,
                    reason="zero_support",
                    output_path=exclusion_output_path,
                )
            else:
                summary["candidate"] = candidate.name

                append_summary_csv(
                    summary=summary,
                    output_path=summary_stream_path,
                )

            append_candidate_timing_csv(
                record=build_candidate_timing_record(
                    candidate=candidate.name,
                    filter_seconds=(
                        filter_seconds_by_candidate[
                            candidate.name
                        ]
                    ),
                    process_seconds=(
                        process_seconds_by_candidate[
                            candidate.name
                        ]
                    ),
                    finalize_seconds=finalize_seconds,
                ),
                output_path=timing_output_path,
            )

            del summary

        del engines
        del filter_seconds_by_candidate
        del process_seconds_by_candidate
        gc.collect()

    final_summary = load_summary_csv(
        summary_stream_path,
    )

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

    final_summary.to_csv(output_path, index=False)

    ranking = CandidateRanker().rank_frame(
        final_summary,
        excluded_years=PARTIAL_FORWARD_YEARS,
    )
    ranking.to_csv(ranking_output_path, index=False)

    forward_report = CandidateForwardReporter().build(
        final_summary,
        forward_years=PARTIAL_FORWARD_YEARS,
    )

    forward_report.to_csv(
        forward_report_output_path,
        index=False,
    )

    feature_summary = CandidateFeatureSummary().build(final_summary)
    feature_summary.to_csv(
        feature_summary_output_path,
        index=False,
    )

    feature_importance = FeatureImportanceReport().build(
        feature_summary
    )
    feature_importance.to_csv(
        feature_importance_output_path,
        index=False,
    )

    interaction_survival_report = (
        build_interaction_survival_report(
            final_summary,
            report=InteractionSurvivalReport(
                analyzer=InteractionSurvivalAnalyzer(),
            ),
        )
    )

    export_interaction_survival_report(
        interaction_survival_report,
        interaction_survival_output_path,
    )

    print()
    print(final_summary.head(30).to_string(index=False))
    print()
    print(f"Saved discovery results to: {output_path}")
    print(f"Saved ranking results to: {ranking_output_path}")
    print(f"Saved feature summary to: {feature_summary_output_path}")



def main() -> None:
    run_candidate_discovery(
        candidate_source=load_candidate_source(),
        output_path=OUTPUT_PATH,
        summary_stream_path=SUMMARY_STREAM_PATH,
        timing_output_path=TIMING_OUTPUT_PATH,
        ranking_output_path=RANKING_OUTPUT_PATH,
        forward_report_output_path=FORWARD_REPORT_OUTPUT_PATH,
        feature_summary_output_path=FEATURE_SUMMARY_OUTPUT_PATH,
        feature_importance_output_path=FEATURE_IMPORTANCE_OUTPUT_PATH,
        interaction_survival_output_path=(
            INTERACTION_SURVIVAL_OUTPUT_PATH
        ),
        exclusion_output_path=EXCLUSION_OUTPUT_PATH,
    )

def build_interaction_survival_report(
    observations: pd.DataFrame,
    *,
    report,
) -> pd.DataFrame:
    return report.build(observations)


def export_interaction_survival_report(
    report: pd.DataFrame,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report.to_csv(
        output_path,
        index=False,
    )


if __name__ == "__main__":
    main()
