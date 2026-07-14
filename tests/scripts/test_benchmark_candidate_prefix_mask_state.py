from __future__ import annotations

import scripts.benchmark_candidate_prefix_mask_state as benchmark


def test_select_median_profile_returns_profile_nearest_median_elapsed() -> None:
    runs = [
        (
            0.30,
            {
                "atomic_index_lookup": 0.10,
            },
        ),
        (
            0.10,
            {
                "atomic_index_lookup": 0.02,
            },
        ),
        (
            0.20,
            {
                "atomic_index_lookup": 0.05,
            },
        ),
    ]

    elapsed, timings = benchmark.select_median_profile(runs)

    assert elapsed == 0.20
    assert timings == {
        "atomic_index_lookup": 0.05,
    }


def test_format_benchmark_profile_sections_includes_both_paths() -> None:
    report = benchmark.format_benchmark_profile_sections(
        rows=250_000,
        candidates=84,
        repeats=7,
        baseline_timings={
            "atomic_index_lookup": 0.08,
            "mask_combination": 0.04,
        },
        prefix_timings={
            "prefix_resolution": 0.10,
        },
    )

    assert "Baseline Profile" in report
    assert "Prefix Profile" in report

    assert "Atomic index lookup:" in report
    assert "Mask combination:" in report
    assert "Prefix resolution:" in report
