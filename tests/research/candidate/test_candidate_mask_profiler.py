from __future__ import annotations

from unittest.mock import Mock

import pytest

from src.research.candidate.candidate_mask_profiler import (
    CandidateMaskProfiler,
)


def test_measure_accumulates_elapsed_time_by_label() -> None:
    clock = Mock(
        side_effect=[
            10.0,
            10.4,
            20.0,
            20.6,
        ],
    )
    profiler = CandidateMaskProfiler(clock=clock)

    with profiler.measure("prefix_resolution"):
        pass

    with profiler.measure("prefix_resolution"):
        pass

    assert profiler.timings() == pytest.approx(
        {
            "prefix_resolution": 1.0,
        }
    )


def test_timings_returns_copy_of_internal_state() -> None:
    clock = Mock(
        side_effect=[
            5.0,
            5.25,
        ],
    )
    profiler = CandidateMaskProfiler(clock=clock)

    with profiler.measure("mask_combination"):
        pass

    timings = profiler.timings()
    timings["mask_combination"] = 99.0

    assert profiler.timings() == pytest.approx(
        {
            "mask_combination": 0.25,
        }
    )


def test_measure_records_elapsed_time_when_block_raises() -> None:
    clock = Mock(
        side_effect=[
            1.0,
            1.5,
        ],
    )
    profiler = CandidateMaskProfiler(clock=clock)

    with pytest.raises(RuntimeError):
        with profiler.measure("candidate_evaluation"):
            raise RuntimeError("boom")

    assert profiler.timings() == pytest.approx(
        {
            "candidate_evaluation": 0.5,
        }
    )
