from __future__ import annotations

import inspect
from contextlib import contextmanager
from typing import Iterator

import pandas as pd

from src.research.candidate.candidate_mask_resolver import (
    CandidateMaskResolver,
)


class SpyProfiler:
    def __init__(self) -> None:
        self.labels: list[str] = []

    @contextmanager
    def measure(
        self,
        label: str,
    ) -> Iterator[None]:
        self.labels.append(label)
        yield


class StubPrefixMaskState:
    def __init__(
        self,
        result: pd.Series,
    ) -> None:
        self.result = result

    def get(
        self,
        **kwargs,
    ) -> pd.Series:
        return self.result


def test_candidate_mask_resolver_accepts_optional_profiler() -> None:
    parameters = inspect.signature(
        CandidateMaskResolver.__init__,
    ).parameters

    assert "profiler" in parameters
    assert parameters["profiler"].default is None


def test_resolve_profiles_prefix_resolution_path() -> None:
    observations = pd.DataFrame(
        {
            "session": ["London", "Asia"],
        }
    )
    expected = pd.Series(
        [True, False],
        index=observations.index,
    )
    profiler = SpyProfiler()
    prefix_mask_state = StubPrefixMaskState(expected)

    resolver = CandidateMaskResolver(
        profiler=profiler,
    )

    result = resolver.resolve(
        observations=observations,
        filters=(("session", "London"),),
        mask_index=object(),
        prefix_mask_state=prefix_mask_state,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )
    assert profiler.labels == [
        "prefix_resolution",
    ]


class StubMaskIndex:
    def __init__(
        self,
        masks: dict[tuple[str, object], pd.Series],
    ) -> None:
        self.masks = masks

    def get(
        self,
        *,
        observations: pd.DataFrame,
        column: str,
        value: object,
    ) -> pd.Series:
        return self.masks[(column, value)]


def test_resolve_profiles_atomic_lookup_and_mask_combination() -> None:
    observations = pd.DataFrame(
        {
            "session": ["London", "London", "Asia"],
            "atr_regime": ["high", "low", "high"],
        }
    )
    mask_index = StubMaskIndex(
        {
            (
                "session",
                "London",
            ): pd.Series(
                [True, True, False],
                index=observations.index,
            ),
            (
                "atr_regime",
                "high",
            ): pd.Series(
                [True, False, True],
                index=observations.index,
            ),
        }
    )
    profiler = SpyProfiler()

    resolver = CandidateMaskResolver(
        profiler=profiler,
    )

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "London"),
            ("atr_regime", "high"),
        ),
        mask_index=mask_index,
    )

    expected = pd.Series(
        [True, False, False],
        index=observations.index,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )
    assert profiler.labels == [
        "atomic_index_lookup",
        "atomic_index_lookup",
        "mask_combination",
    ]


def test_resolve_profiles_direct_comparison_and_mask_combination() -> None:
    observations = pd.DataFrame(
        {
            "session": ["London", "London", "Asia"],
            "weekday": ["Monday", "Tuesday", "Monday"],
        }
    )
    profiler = SpyProfiler()

    resolver = CandidateMaskResolver(
        profiler=profiler,
    )

    result = resolver.resolve(
        observations=observations,
        filters=(
            ("session", "London"),
            ("weekday", "Monday"),
        ),
    )

    expected = pd.Series(
        [True, False, False],
        index=observations.index,
    )

    pd.testing.assert_series_equal(
        result,
        expected,
    )
    assert profiler.labels == [
        "direct_comparison",
        "direct_comparison",
        "mask_combination",
    ]
