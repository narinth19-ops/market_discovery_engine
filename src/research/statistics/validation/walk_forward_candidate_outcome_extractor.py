from __future__ import annotations

import pandas as pd

from src.research.candidate.generator import (
    Candidate,
)
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.walk_forward.incremental import (
    IncrementalWalkForward,
)


class WalkForwardCandidateOutcomeExtractor:
    """
    Extract candidate outcomes using the same
    walk-forward transformation pipeline.

    This avoids leakage by collecting only
    test-year outcomes after walk-forward processing.
    """

    def extract(
        self,
        candidate: Candidate,
        repository: ObservationCacheRepository,
    ) -> pd.Series:
        walk_forward = IncrementalWalkForward(
            collect_outcomes=True,
        )

        for year, observations in repository.iter_years():
            walk_forward.process_year(
                year=year,
                observations=observations,
                candidate_filter=candidate.filters,
            )

        return pd.Series(
            walk_forward.collected_outcomes(),
            dtype=float,
        )
