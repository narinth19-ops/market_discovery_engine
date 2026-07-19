from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.candidate.generator import Candidate
from src.research.candidate.parser import CandidateParser
from src.research.observations.repository import ObservationCacheRepository
from src.research.statistics.validation.cached_candidate_validation_runner import (
    CachedCandidateValidationRunner,
)
from src.research.statistics.validation.streaming_candidate_validation_runner import (
    StreamingCandidateValidationRunner,
)
from src.research.statistics.validation.walk_forward_outcome_cache import (
    WalkForwardOutcomeCacheBuilder,
)


CANDIDATES = [
    "atr_regime=high__pdl_distance_bucket=above",
    "atr_regime=high__pdh_distance_bucket=below",
    "atr_regime=high__parkinson_volatility_regime=high",
    "atr_regime=high__pdh_distance_bucket=below__pdl_distance_bucket=above",
    "pdh_distance_bucket=below__pdl_distance_bucket=above__atr_regime=high",
]


def test_cached_and_streaming_validation_are_equivalent():
    parser = CandidateParser()

    candidates = [
        Candidate(
            name=name,
            filters=parser.parse(name),
        )
        for name in CANDIDATES
    ]

    repository = ObservationCacheRepository(
        cache_dir=Path(
            "data/cache/observations"
        ),
    )

    cache = WalkForwardOutcomeCacheBuilder().build(
        candidates,
        repository,
    )

    cached_runner = CachedCandidateValidationRunner()

    cached_rows = []

    for candidate in candidates:
        result = cached_runner.validate(
            candidate.name,
            cache,
        )

        cached_rows.append(
            {
                "candidate": result.candidate,
                "sample_size": result.sample_size,
                "mean_return": result.mean_return,
                "effect_size": result.effect_size,
                "p_value": result.p_value,
            }
        )

    cached = pd.DataFrame(cached_rows)

    streaming = (
        StreamingCandidateValidationRunner()
        .validate(
            candidates,
            repository,
        )
    )

    merged = cached.merge(
        streaming[
            [
                "candidate",
                "sample_size",
                "mean_return",
                "effect_size",
                "p_value",
            ]
        ],
        on="candidate",
        suffixes=(
            "_cached",
            "_stream",
        ),
    )

    assert (
        merged["sample_size_cached"]
        ==
        merged["sample_size_stream"]
    ).all()

    assert (
        merged["mean_return_cached"]
        .sub(
            merged["mean_return_stream"]
        )
        .abs()
        .max()
        < 1e-12
    )

    assert (
        merged["effect_size_cached"]
        .sub(
            merged["effect_size_stream"]
        )
        .abs()
        .max()
        < 1e-12
    )
