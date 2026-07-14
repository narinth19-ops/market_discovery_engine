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
