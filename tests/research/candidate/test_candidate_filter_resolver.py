from __future__ import annotations

import inspect

import pandas as pd

from src.research.candidate.filters import CandidateFilter


class SpyResolver:
    def __init__(self) -> None:
        self.received_observations: pd.DataFrame | None = None
        self.received_filters = None
        self.received_mask_index = None
        self.received_prefix_mask_state = None

    def resolve(
        self,
        *,
        observations: pd.DataFrame,
        filters,
        mask_index=None,
        prefix_mask_state=None,
    ) -> pd.Series:
        self.received_observations = observations
        self.received_filters = filters
        self.received_mask_index = mask_index
        self.received_prefix_mask_state = prefix_mask_state

        return pd.Series(
            [True, False],
            index=observations.index,
        )


def test_candidate_filter_accepts_optional_resolver() -> None:
    parameters = inspect.signature(
        CandidateFilter.__init__,
    ).parameters

    assert "resolver" in parameters
    assert parameters["resolver"].default is None


def test_apply_delegates_mask_resolution_to_injected_resolver() -> None:
    observations = pd.DataFrame(
        {
            "session": ["London", "Asia"],
            "outcome_value": [0.25, -0.25],
        }
    )
    resolver = SpyResolver()
    candidate_filter = CandidateFilter(
        resolver=resolver,
    )

    result = candidate_filter.apply(
        data=observations,
        filters={
            "session": "London",
        },
        mask_index="mask-index",
        prefix_mask_state="prefix-state",
    )

    expected = observations.iloc[[0]].copy()

    pd.testing.assert_frame_equal(
        result,
        expected,
    )
    assert resolver.received_observations is observations
    assert resolver.received_filters == (
        ("session", "London"),
    )
    assert resolver.received_mask_index == "mask-index"
    assert resolver.received_prefix_mask_state == "prefix-state"
