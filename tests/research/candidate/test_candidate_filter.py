from __future__ import annotations

import pandas as pd

from src.research.candidate.filters import CandidateFilter
from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)


from src.research.candidate.candidate_mask_index import (
    CandidateMaskIndex,
)


def test_apply_uses_optional_mask_index() -> None:
    data = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "value": [
                1,
                2,
                3,
            ],
        }
    )

    mask_index = CandidateMaskIndex(data)

    result = CandidateFilter().apply(
        data=data,
        filters={
            "session": "Asia",
        },
        mask_index=mask_index,
    )

    expected = data.iloc[[0, 2]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


class SpyPrefixMaskState:
    def __init__(self) -> None:
        self.received_filters = None
        self.received_atomic_mask_index = None

    def get(
        self,
        observations: pd.DataFrame,
        filters,
        atomic_mask_index,
    ) -> pd.Series:
        self.received_filters = filters
        self.received_atomic_mask_index = atomic_mask_index

        return pd.Series(
            [False, True, False],
            index=observations.index,
        )


def test_apply_uses_optional_prefix_mask_state() -> None:
    data = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
            "value": [
                1,
                2,
                3,
            ],
        }
    )

    atomic_mask_index = CandidateMaskIndex(data)
    prefix_mask_state = SpyPrefixMaskState()

    result = CandidateFilter().apply(
        data=data,
        filters={
            "session": "London",
            "atr_regime": "high",
        },
        mask_index=atomic_mask_index,
        prefix_mask_state=prefix_mask_state,
    )

    expected = data.iloc[[1]]

    pd.testing.assert_frame_equal(
        result,
        expected,
    )

    assert prefix_mask_state.received_filters == (
        (
            "session",
            "London",
        ),
        (
            "atr_regime",
            "high",
        ),
    )
    assert (
        prefix_mask_state.received_atomic_mask_index
        is atomic_mask_index
    )


def test_apply_uses_candidate_mask_resolver(
    monkeypatch,
) -> None:
    import pandas as pd

    from src.research.candidate.filters import (
        CandidateFilter,
    )

    observations = pd.DataFrame(
        {
            "session": ["Asia", "London"],
        }
    )

    expected_mask = pd.Series(
        [True, False],
        index=observations.index,
    )

    received = {}

    class SpyResolver:
        def resolve(
            self,
            *,
            observations,
            filters,
            mask_index=None,
            prefix_mask_state=None,
        ):
            received["observations"] = observations
            received["filters"] = filters
            received["mask_index"] = mask_index
            received["prefix_mask_state"] = prefix_mask_state
            return expected_mask

    monkeypatch.setattr(
        "src.research.candidate.filters.CandidateMaskResolver",
        SpyResolver,
    )

    result = CandidateFilter().apply(
        observations,
        {
            "session": "Asia",
        },
    )

    pd.testing.assert_frame_equal(
        result,
        observations.iloc[[0]].copy(),
    )

    assert received["filters"] == (
        ("session", "Asia"),
    )
