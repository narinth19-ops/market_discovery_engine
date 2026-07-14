from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from statistics import median
from time import perf_counter

import pandas as pd

from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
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
) -> tuple[float, list[int]]:
    candidate_filter = CandidateFilter()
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

    return elapsed, counts


def run_prefix_reuse(
    observations: pd.DataFrame,
    candidates,
) -> tuple[float, list[int]]:
    candidate_filter = CandidateFilter()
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

    return elapsed, counts


def main() -> None:
    observations = build_observations()
    candidates = build_candidates()

    baseline_seconds = []
    prefix_seconds = []

    for _ in range(REPEAT_COUNT):
        baseline_elapsed, baseline_counts = (
            run_baseline(
                observations,
                candidates,
            )
        )
        prefix_elapsed, prefix_counts = (
            run_prefix_reuse(
                observations,
                candidates,
            )
        )

        if baseline_counts != prefix_counts:
            raise AssertionError(
                "baseline and prefix-reuse results differ"
            )

        baseline_seconds.append(baseline_elapsed)
        prefix_seconds.append(prefix_elapsed)

    baseline_median = median(baseline_seconds)
    prefix_median = median(prefix_seconds)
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


if __name__ == "__main__":
    main()
