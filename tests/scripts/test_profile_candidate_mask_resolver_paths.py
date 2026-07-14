from __future__ import annotations

import scripts.profile_candidate_mask_resolver_paths as profiler


def test_format_profile_report_includes_all_execution_paths() -> None:
    timings = {
        "prefix_resolution": 0.10,
        "atomic_index_lookup": 0.20,
        "direct_comparison": 0.05,
        "mask_combination": 0.15,
        "candidate_evaluation": 0.50,
    }

    report = profiler.format_profile_report(
        rows=250_000,
        candidates=84,
        repeats=7,
        timings=timings,
    )

    assert "Rows: 250,000" in report
    assert "Candidates: 84" in report
    assert "Repeats: 7" in report

    assert "Prefix resolution:" in report
    assert "Atomic index lookup:" in report
    assert "Direct comparison:" in report
    assert "Mask combination:" in report
    assert "Candidate evaluation:" in report
    assert "Total:" in report

    assert "10.00%" in report
    assert "20.00%" in report
    assert "5.00%" in report
    assert "15.00%" in report
    assert "50.00%" in report


def test_format_profile_report_handles_zero_total_time() -> None:
    timings = {
        "prefix_resolution": 0.0,
        "atomic_index_lookup": 0.0,
        "direct_comparison": 0.0,
        "mask_combination": 0.0,
        "candidate_evaluation": 0.0,
    }

    report = profiler.format_profile_report(
        rows=10,
        candidates=1,
        repeats=1,
        timings=timings,
    )

    assert "Total:" in report
    assert report.count("0.00%") == 5
