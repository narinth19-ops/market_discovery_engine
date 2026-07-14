from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from statistics import median
from time import perf_counter

import pandas as pd

from scripts.profile_candidate_mask_resolver_paths import (
    format_profile_report,
)
from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)
from src.research.candidate.candidate_mask_profiler import (
    CandidateMaskProfiler,
)
from src.research.candidate.candidate_mask_resolver import (
    CandidateMaskResolver,
)
from src.research.candidate.candidate_prefix_mask_state import (
    CandidatePrefixMaskState,
)
from src.research.candidate.filters import CandidateFilter
from src.research.candidate.generator import CandidateGenerator


ROW_COUNT = 250_000
REPEAT_COUNT = 7


def build_observations() -> pd.DataFrame:
    sessions = ("Asia", "London", "NewYork")
    atr_regimes = ("low", "mid", "high")
    weekdays = (
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
    )

    return pd.DataFrame(
        {
            "session": [
                sessions[index % len(sessions)]
                for index in range(ROW_COUNT)
            ],
            "atr_regime": [
                atr_regimes[index % len(atr_regimes)]
                for index in range(ROW_COUNT)
            ],
            "weekday": [
                weekdays[index % len(weekdays)]
                for index in range(ROW_COUNT)
            ],
            "outcome_value": [
                0.10 if index % 2 == 0 else -0.10
                for index in range(ROW_COUNT)
            ],
        }
    )


def build_candidates():
    return CandidateGenerator().generate(
        dimensions={
            "session": [
                "Asia",
                "London",
                "NewYork",
            ],
            "atr_regime": [
                "low",
                "mid",
                "high",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
            ],
        },
        include_single_dimension=False,
        max_depth=3,
    )


def run_baseline(
    observations: pd.DataFrame,
    candidates,
) -> tuple[float, list[int], dict[str, float]]:
    profiler = CandidateMaskProfiler()
    resolver = CandidateMaskResolver(
        profiler=profiler,
    )
    candidate_filter = CandidateFilter(
        resolver=resolver,
    )
    mask_index = CandidateMaskIndex(observations)

    counts = []
    started = perf_counter()

    for candidate in candidates:
        result = candidate_filter.apply(
            data=observations,
            filters=candidate.filters,
            mask_index=mask_index,
        )
        counts.append(len(result))

    elapsed = perf_counter() - started

    return elapsed, counts, profiler.timings()


def run_prefix_reuse(
    observations: pd.DataFrame,
    candidates,
) -> tuple[float, list[int], dict[str, float]]:
    profiler = CandidateMaskProfiler()
    resolver = CandidateMaskResolver(
        profiler=profiler,
    )
    candidate_filter = CandidateFilter(
        resolver=resolver,
    )
    mask_index = CandidateMaskIndex(observations)
    prefix_mask_state = CandidatePrefixMaskState()

    counts = []
    started = perf_counter()

    for candidate in candidates:
        result = candidate_filter.apply(
            data=observations,
            filters=candidate.filters,
            mask_index=mask_index,
            prefix_mask_state=prefix_mask_state,
        )
        counts.append(len(result))

    elapsed = perf_counter() - started

    return elapsed, counts, profiler.timings()


def select_median_profile(
    runs: list[tuple[float, dict[str, float]]],
) -> tuple[float, dict[str, float]]:
    median_elapsed = median(
        elapsed
        for elapsed, _ in runs
    )

    return min(
        runs,
        key=lambda run: abs(run[0] - median_elapsed),
    )


def format_benchmark_profile_sections(
    *,
    rows: int,
    candidates: int,
    repeats: int,
    baseline_timings: dict[str, float],
    prefix_timings: dict[str, float],
) -> str:
    baseline_report = format_profile_report(
        rows=rows,
        candidates=candidates,
        repeats=repeats,
        timings=baseline_timings,
    )
    prefix_report = format_profile_report(
        rows=rows,
        candidates=candidates,
        repeats=repeats,
        timings=prefix_timings,
    )

    return "\n".join(
        [
            "Baseline Profile",
            baseline_report,
            "",
            "Prefix Profile",
            prefix_report,
        ]
    )


def main() -> None:
    observations = build_observations()
    candidates = build_candidates()

    baseline_runs = []
    prefix_runs = []

    for _ in range(REPEAT_COUNT):
        (
            baseline_elapsed,
            baseline_counts,
            baseline_timings,
        ) = run_baseline(
            observations,
            candidates,
        )
        (
            prefix_elapsed,
            prefix_counts,
            prefix_timings,
        ) = run_prefix_reuse(
            observations,
            candidates,
        )

        if baseline_counts != prefix_counts:
            raise AssertionError(
                "baseline and prefix-reuse results differ"
            )

        baseline_runs.append(
            (
                baseline_elapsed,
                baseline_timings,
            )
        )
        prefix_runs.append(
            (
                prefix_elapsed,
                prefix_timings,
            )
        )

    baseline_median, baseline_timings = (
        select_median_profile(baseline_runs)
    )
    prefix_median, prefix_timings = (
        select_median_profile(prefix_runs)
    )

    speedup = baseline_median / prefix_median
    improvement_percent = (
        1.0 - prefix_median / baseline_median
    ) * 100.0

    print(f"Rows: {len(observations):,}")
    print(f"Candidates: {len(candidates):,}")
    print(f"Repeats: {REPEAT_COUNT}")
    print(
        "Baseline median: "
        f"{baseline_median:.6f} seconds"
    )
    print(
        "Prefix median:   "
        f"{prefix_median:.6f} seconds"
    )
    print(f"Speedup:         {speedup:.3f}x")
    print(
        "Improvement:     "
        f"{improvement_percent:.2f}%"
    )
    print()
    print(
        format_benchmark_profile_sections(
            rows=len(observations),
            candidates=len(candidates),
            repeats=REPEAT_COUNT,
            baseline_timings=baseline_timings,
            prefix_timings=prefix_timings,
        )
    )


if __name__ == "__main__":
    main()
