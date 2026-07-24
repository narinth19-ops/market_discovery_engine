from __future__ import annotations

import pandas as pd
import pandas.testing as pdt

from src.research.analysis.edge_cluster_builder import (
    EdgeClusterBuilder,
)


def _canonical_patterns() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "canonical_rank": [
                1,
                2,
                3,
                4,
            ],
            "pattern": [
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
                (
                    "pdl_distance_bucket=above"
                    "__weekday=Monday"
                ),
                (
                    "parkinson_volatility_regime=high"
                    "__breakout_strength_bucket=Q3"
                ),
            ],
        }
    )


def test_build_clusters_patterns_by_representative_jaccard_similarity(
) -> None:
    builder = EdgeClusterBuilder(
        minimum_similarity=0.50,
    )

    result = builder.build(
        _canonical_patterns()
    )

    first_cluster = result.loc[
        result["pattern"].isin(
            [
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                ),
                (
                    "breakout_strength_bucket=Q3"
                    "__parkinson_volatility_regime=high"
                    "__pdh_distance_bucket=below"
                ),
            ]
        )
    ]

    assert first_cluster["cluster_id"].nunique() == 1

    unrelated_cluster = result.loc[
        result["pattern"].eq(
            (
                "pdl_distance_bucket=above"
                "__weekday=Monday"
            )
        ),
        "cluster_id",
    ].iloc[0]

    assert unrelated_cluster != (
        first_cluster["cluster_id"].iloc[0]
    )


def test_build_uses_best_ranked_pattern_as_cluster_representative(
) -> None:
    builder = EdgeClusterBuilder(
        minimum_similarity=0.50,
    )

    result = builder.build(
        _canonical_patterns()
    )

    child = result.loc[
        result["pattern"].eq(
            (
                "breakout_strength_bucket=Q3"
                "__parkinson_volatility_regime=high"
                "__pdh_distance_bucket=below"
            )
        )
    ].iloc[0]

    assert child["cluster_representative"] == (
        "breakout_strength_bucket=Q3"
        "__parkinson_volatility_regime=high"
    )

    assert child[
        "similarity_to_representative"
    ] == 2 / 3


def test_build_canonicalizes_pattern_component_order(
) -> None:
    builder = EdgeClusterBuilder(
        minimum_similarity=0.50,
    )

    result = builder.build(
        _canonical_patterns()
    )

    canonical_pattern = (
        "breakout_strength_bucket=Q3"
        "__parkinson_volatility_regime=high"
    )

    normalized = result.loc[
        result["pattern"].eq(
            canonical_pattern
        )
    ]

    assert len(normalized) == 1
    assert normalized[
        "canonical_rank"
    ].iloc[0] == 1
    assert normalized[
        "cluster_representative"
    ].iloc[0] == canonical_pattern


def test_build_is_independent_of_input_row_order(
) -> None:
    builder = EdgeClusterBuilder(
        minimum_similarity=0.50,
    )

    canonical = _canonical_patterns()

    expected = builder.build(
        canonical
    )

    shuffled = builder.build(
        canonical.sample(
            frac=1.0,
            random_state=42,
        ).reset_index(drop=True)
    )

    columns = [
        "cluster_id",
        "canonical_rank",
        "pattern",
        "cluster_representative",
        "cluster_size",
        "similarity_to_representative",
    ]

    expected = (
        expected.loc[:, columns]
        .sort_values(
            by=[
                "canonical_rank",
                "pattern",
            ],
            kind="stable",
        )
        .reset_index(drop=True)
    )

    shuffled = (
        shuffled.loc[:, columns]
        .sort_values(
            by=[
                "canonical_rank",
                "pattern",
            ],
            kind="stable",
        )
        .reset_index(drop=True)
    )

    pdt.assert_frame_equal(
        expected,
        shuffled,
    )


def test_build_does_not_double_count_duplicate_canonical_patterns(
) -> None:
    canonical_patterns = pd.DataFrame(
        {
            "canonical_rank": [
                1,
                2,
            ],
            "pattern": [
                "feature_a=high__feature_b=low",
                "feature_b=low__feature_a=high",
            ],
        }
    )

    builder = EdgeClusterBuilder(
        minimum_similarity=0.50,
    )

    result = builder.build(
        canonical_patterns
    )

    assert len(result) == 1
    assert result["cluster_size"].iloc[0] == 1
