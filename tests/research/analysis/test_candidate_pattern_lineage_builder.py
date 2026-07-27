from __future__ import annotations

import pandas as pd
import pandas.testing as pdt
import pytest

from src.research.analysis.candidate_pattern_lineage_builder import (
    CandidatePatternLineageBuilder,
)


def _selection_report() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                (
                    "weekday=Monday"
                    "__atr_regime=high"
                    "__session=London"
                ),
                (
                    "atr_regime=high"
                    "__weekday=Tuesday"
                ),
            ],
            "selected": [True, False],
        }
    )


def _canonical_patterns() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "canonical_rank": [2, 1],
            "pattern": [
                "weekday=Monday__session=London",
                "session=London",
            ],
            "selection_reason": [
                "incremental_improvement",
                "root_pattern",
            ],
        }
    )


def _clusters() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "cluster_id": [
                "CLUSTER_0001",
                "CLUSTER_0001",
            ],
            "canonical_rank": [1, 2],
            "pattern": [
                "session=London",
                "session=London__weekday=Monday",
            ],
            "cluster_representative": [
                "session=London",
                "session=London",
            ],
            "similarity_to_representative": [
                1.0,
                0.5,
            ],
        }
    )


def test_build_records_complete_candidate_pattern_cluster_lineage(
) -> None:
    result = CandidatePatternLineageBuilder(
        base_filters={"atr_regime": "high"},
    ).build(
        selection_report=_selection_report(),
        canonical_patterns=_canonical_patterns(),
        clusters=_clusters(),
    )

    assert result.columns.tolist() == [
        "lineage_id",
        "candidate",
        "candidate_selected",
        "membership_status",
        "relationship",
        "canonical_pattern",
        "canonical_rank",
        "canonical_selection_reason",
        "cluster_id",
        "cluster_representative",
        "similarity_to_representative",
    ]

    monday = (
        "atr_regime=high"
        "__session=London"
        "__weekday=Monday"
    )
    tuesday = (
        "atr_regime=high"
        "__weekday=Tuesday"
    )

    assert result["candidate"].tolist() == [
        monday,
        monday,
        tuesday,
    ]
    assert result["lineage_id"].tolist() == [
        "LINEAGE_000001",
        "LINEAGE_000002",
        "LINEAGE_000003",
    ]

    matched = result.loc[
        result["candidate"].eq(monday)
    ]
    assert matched["canonical_pattern"].tolist() == [
        "session=London",
        "session=London__weekday=Monday",
    ]
    assert matched["cluster_id"].eq(
        "CLUSTER_0001"
    ).all()
    assert matched["candidate_selected"].eq(
        True
    ).all()
    assert matched["relationship"].eq(
        "contains_canonical_pattern"
    ).all()

    no_match = result.loc[
        result["candidate"].eq(tuesday)
    ].iloc[0]
    assert no_match["candidate_selected"] == False
    assert no_match["membership_status"] == (
        "no_canonical_pattern"
    )
    assert no_match["relationship"] == (
        "no_canonical_pattern"
    )
    assert pd.isna(no_match["canonical_pattern"])
    assert pd.isna(no_match["cluster_id"])

    prohibited = {
        "dominance",
        "equivalence",
        "redundancy",
        "superiority",
    }
    assert prohibited.isdisjoint(result.columns)


def test_build_is_deterministic_under_input_reordering(
) -> None:
    builder = CandidatePatternLineageBuilder(
        base_filters={"atr_regime": "high"},
    )

    first = builder.build(
        selection_report=_selection_report(),
        canonical_patterns=_canonical_patterns(),
        clusters=_clusters(),
    )
    repeated = builder.build(
        selection_report=_selection_report().iloc[::-1],
        canonical_patterns=_canonical_patterns().iloc[::-1],
        clusters=_clusters().iloc[::-1],
    )

    pdt.assert_frame_equal(first, repeated)


def test_build_rejects_missing_cluster_assignment(
) -> None:
    clusters = _clusters().loc[
        lambda frame: frame["canonical_rank"].eq(1)
    ]

    with pytest.raises(
        ValueError,
        match="cluster pattern set must exactly match",
    ):
        CandidatePatternLineageBuilder(
            base_filters={"atr_regime": "high"},
        ).build(
            selection_report=_selection_report(),
            canonical_patterns=_canonical_patterns(),
            clusters=clusters,
        )


def test_build_rejects_duplicate_candidate_identity(
) -> None:
    selection = pd.concat(
        [
            _selection_report(),
            _selection_report().iloc[[0]],
        ],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="duplicate canonical candidate",
    ):
        CandidatePatternLineageBuilder(
            base_filters={"atr_regime": "high"},
        ).build(
            selection_report=selection,
            canonical_patterns=_canonical_patterns(),
            clusters=_clusters(),
        )


def test_build_rejects_missing_required_columns() -> None:
    with pytest.raises(
        ValueError,
        match="selection report is missing required columns",
    ):
        CandidatePatternLineageBuilder().build(
            selection_report=pd.DataFrame(
                {"candidate": ["weekday=Monday"]}
            ),
            canonical_patterns=_canonical_patterns(),
            clusters=_clusters(),
        )


def test_build_allows_empty_canonical_universe() -> None:
    canonical = _canonical_patterns().iloc[0:0]
    clusters = _clusters().iloc[0:0]

    result = CandidatePatternLineageBuilder(
        base_filters={"atr_regime": "high"},
    ).build(
        selection_report=_selection_report(),
        canonical_patterns=canonical,
        clusters=clusters,
    )

    assert len(result) == 2
    assert result["membership_status"].eq(
        "no_canonical_pattern"
    ).all()
