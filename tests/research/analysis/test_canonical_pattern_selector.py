import pandas as pd
import pytest

from src.research.analysis.canonical_pattern_selector import (
    CanonicalPatternSelector,
)


def _pattern_ranking() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "pattern_rank": [
                4,
                2,
                1,
                3,
                5,
            ],
            "pattern_size": [
                1,
                2,
                3,
                2,
                2,
            ],
            "pattern": [
                "feature_a=high",
                "feature_a=high__feature_b=above",
                (
                    "feature_a=high"
                    "__feature_b=above"
                    "__feature_c=Q3"
                ),
                "feature_d=low__feature_e=normal",
                "feature_a=high__feature_f=low",
            ],
            "validated_edges": [
                30,
                18,
                12,
                8,
                10,
            ],
            "all_candidates": [
                100,
                30,
                20,
                25,
                40,
            ],
            "posterior_confidence": [
                0.30,
                0.50,
                0.55,
                0.32,
                0.28,
            ],
            "posterior_lift": [
                1.50,
                2.50,
                2.75,
                1.60,
                1.40,
            ],
            "support_reliability": [
                0.91,
                0.75,
                0.67,
                0.71,
                0.80,
            ],
            "pattern_score": [
                0.40,
                0.75,
                0.82,
                0.50,
                0.35,
            ],
        }
    )


def _dominance() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "parent_pattern": [
                "feature_a=high",
                (
                    "feature_a=high"
                    "__feature_b=above"
                ),
                "feature_a=high",
            ],
            "parent_pattern_size": [
                1,
                2,
                1,
            ],
            "parent_pattern_rank": [
                4,
                2,
                4,
            ],
            "child_pattern": [
                (
                    "feature_a=high"
                    "__feature_b=above"
                ),
                (
                    "feature_a=high"
                    "__feature_b=above"
                    "__feature_c=Q3"
                ),
                (
                    "feature_a=high"
                    "__feature_f=low"
                ),
            ],
            "child_pattern_size": [
                2,
                3,
                2,
            ],
            "child_pattern_rank": [
                2,
                1,
                5,
            ],
            "added_dimensions": [
                "feature_b=above",
                "feature_c=Q3",
                "feature_f=low",
            ],
            "validated_edges": [
                18,
                12,
                10,
            ],
            "all_candidates": [
                30,
                20,
                40,
            ],
            "posterior_confidence": [
                0.50,
                0.55,
                0.28,
            ],
            "parent_posterior_confidence": [
                0.30,
                0.50,
                0.30,
            ],
            "incremental_confidence_gain": [
                0.20,
                0.05,
                -0.02,
            ],
            "posterior_lift": [
                2.50,
                2.75,
                1.40,
            ],
            "parent_posterior_lift": [
                1.50,
                2.50,
                1.50,
            ],
            "incremental_lift_gain": [
                1.00,
                0.25,
                -0.10,
            ],
            "support_reliability": [
                0.75,
                0.67,
                0.80,
            ],
            "pattern_score": [
                0.75,
                0.82,
                0.35,
            ],
            "parent_pattern_score": [
                0.40,
                0.75,
                0.40,
            ],
            "incremental_pattern_score_gain": [
                0.35,
                0.07,
                -0.05,
            ],
        }
    )


def test_select_returns_expected_columns() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    assert result.columns.tolist() == [
        "canonical_rank",
        "pattern_rank",
        "pattern_size",
        "pattern",
        "selection_reason",
        "parent_pattern",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "posterior_lift",
        "support_reliability",
        "pattern_score",
        "incremental_confidence_gain",
        "incremental_lift_gain",
        "incremental_pattern_score_gain",
    ]


def test_select_keeps_root_patterns() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    root = result.loc[
        result["pattern"].eq(
            "feature_a=high"
        )
    ].iloc[0]

    assert root["selection_reason"] == "root_pattern"
    assert pd.isna(root["parent_pattern"])
    assert pd.isna(
        root["incremental_confidence_gain"]
    )


def test_select_keeps_child_with_positive_incremental_gain() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    pattern = (
        "feature_a=high"
        "__feature_b=above"
    )

    row = result.loc[
        result["pattern"].eq(pattern)
    ].iloc[0]

    assert row["selection_reason"] == (
        "incremental_improvement"
    )
    assert row["parent_pattern"] == (
        "feature_a=high"
    )


def test_select_excludes_fully_dominated_child() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    dominated = (
        "feature_a=high"
        "__feature_f=low"
    )

    assert not result["pattern"].eq(
        dominated
    ).any()


def test_select_keeps_single_dimension_pattern_as_root() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    root = "feature_a=high"

    row = result.loc[
        result["pattern"].eq(root)
    ].iloc[0]

    assert row["selection_reason"] == "root_pattern"


def test_select_rejects_child_when_only_score_improves() -> None:
    dominance = _dominance().copy()

    child = (
        "feature_a=high"
        "__feature_f=low"
    )

    mask = dominance["child_pattern"].eq(
        child
    )

    dominance.loc[
        mask,
        "incremental_confidence_gain",
    ] = -0.01

    dominance.loc[
        mask,
        "incremental_lift_gain",
    ] = -0.10

    dominance.loc[
        mask,
        "incremental_pattern_score_gain",
    ] = 0.01

    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=dominance,
    )

    assert not result["pattern"].eq(
        child
    ).any()


def test_select_keeps_child_when_primary_metrics_improve() -> None:
    dominance = _dominance().copy()

    child = (
        "feature_a=high"
        "__feature_f=low"
    )

    mask = dominance["child_pattern"].eq(
        child
    )

    dominance.loc[
        mask,
        "incremental_confidence_gain",
    ] = 0.01

    dominance.loc[
        mask,
        "incremental_lift_gain",
    ] = 0.10

    dominance.loc[
        mask,
        "incremental_pattern_score_gain",
    ] = -0.01

    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=dominance,
    )

    assert result["pattern"].eq(
        child
    ).any()


def test_select_canonicalizes_pattern_order() -> None:
    ranking = _pattern_ranking().copy()
    dominance = _dominance().copy()

    ranking.loc[
        ranking["pattern"].eq(
            (
                "feature_a=high"
                "__feature_b=above"
            )
        ),
        "pattern",
    ] = (
        "feature_b=above"
        "__feature_a=high"
    )

    dominance.loc[
        dominance["child_pattern"].eq(
            (
                "feature_a=high"
                "__feature_b=above"
            )
        ),
        "child_pattern",
    ] = (
        "feature_b=above"
        "__feature_a=high"
    )

    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=dominance,
    )

    assert result["pattern"].eq(
        (
            "feature_a=high"
            "__feature_b=above"
        )
    ).any()


def test_select_orders_results_by_original_pattern_rank() -> None:
    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=_pattern_ranking(),
        pattern_dominance=_dominance(),
    )

    assert result["pattern_rank"].tolist() == sorted(
        result["pattern_rank"].tolist()
    )

    assert result["canonical_rank"].tolist() == list(
        range(
            1,
            len(result) + 1,
        )
    )


def test_select_rejects_empty_pattern_ranking() -> None:
    selector = CanonicalPatternSelector()

    with pytest.raises(
        ValueError,
        match="pattern ranking must not be empty",
    ):
        selector.select(
            pattern_ranking=(
                _pattern_ranking().iloc[0:0]
            ),
            pattern_dominance=_dominance(),
        )


def test_select_rejects_missing_ranking_columns() -> None:
    selector = CanonicalPatternSelector()

    with pytest.raises(
        ValueError,
        match=(
            "pattern ranking is missing "
            "required columns"
        ),
    ):
        selector.select(
            pattern_ranking=pd.DataFrame(
                {
                    "pattern": [
                        "feature_a=high",
                    ],
                }
            ),
            pattern_dominance=_dominance(),
        )


def test_select_rejects_missing_dominance_columns() -> None:
    selector = CanonicalPatternSelector()

    with pytest.raises(
        ValueError,
        match=(
            "pattern dominance is missing "
            "required columns"
        ),
    ):
        selector.select(
            pattern_ranking=_pattern_ranking(),
            pattern_dominance=pd.DataFrame(
                {
                    "child_pattern": [
                        (
                            "feature_a=high"
                            "__feature_b=above"
                        ),
                    ],
                }
            ),
        )


def test_select_collapses_patterns_that_differ_only_by_locked_base_filter(
) -> None:
    ranking = _pattern_ranking().copy()

    duplicate = ranking.loc[
        ranking["pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].copy()

    duplicate.loc[
        :,
        "pattern_rank",
    ] = 6

    duplicate.loc[
        :,
        "pattern_size",
    ] = 3

    duplicate.loc[
        :,
        "pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
        "__feature_b=above"
    )

    ranking = pd.concat(
        [
            ranking,
            duplicate,
        ],
        ignore_index=True,
    )

    dominance = _dominance().copy()

    selector = CanonicalPatternSelector(
        base_filters={
            "locked_regime": "high",
        }
    )

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=dominance,
    )

    normalized = result[
        "pattern"
    ].str.replace(
        "locked_regime=high__",
        "",
        regex=False,
    )

    assert normalized.is_unique

    assert (
        normalized
        == "feature_a=high__feature_b=above"
    ).sum() == 1


def test_select_removes_locked_base_filter_from_pattern_identity(
) -> None:
    ranking = _pattern_ranking().copy()

    ranking.loc[
        ranking["pattern"].eq(
            "feature_a=high__feature_b=above"
        ),
        "pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
        "__feature_b=above"
    )

    ranking.loc[
        ranking["pattern"].eq(
            (
                "locked_regime=high"
                "__feature_a=high"
                "__feature_b=above"
            )
        ),
        "pattern_size",
    ] = 3

    selector = CanonicalPatternSelector(
        base_filters={
            "locked_regime": "high",
        }
    )

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=_dominance(),
    )

    assert result["pattern"].eq(
        "feature_a=high__feature_b=above"
    ).any()

    assert not result[
        "pattern"
    ].str.contains(
        "locked_regime=high",
        regex=False,
    ).any()


def test_select_normalizes_parent_pattern_with_locked_base_filter(
) -> None:
    dominance = _dominance().copy()

    mask = dominance[
        "child_pattern"
    ].eq(
        "feature_a=high__feature_b=above"
    )

    dominance.loc[
        mask,
        "parent_pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
    )

    dominance.loc[
        mask,
        "child_pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
        "__feature_b=above"
    )

    ranking = _pattern_ranking().copy()

    ranking.loc[
        ranking["pattern"].eq(
            "feature_a=high__feature_b=above"
        ),
        "pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
        "__feature_b=above"
    )

    selector = CanonicalPatternSelector(
        base_filters={
            "locked_regime": "high",
        }
    )

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=dominance,
    )

    row = result.loc[
        result["pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].iloc[0]

    assert row["parent_pattern"] == "feature_a=high"
    assert row["added_dimensions"] == "feature_b=above"

def test_select_rejects_child_when_any_immediate_parent_dominates(
) -> None:
    ranking = _pattern_ranking().copy()
    dominance = _dominance().copy()

    child = (
        "feature_a=high"
        "__feature_b=above"
        "__feature_c=Q3"
    )

    additional_parent = pd.DataFrame(
        [
            {
                "parent_pattern": (
                    "feature_a=high"
                    "__feature_c=Q3"
                ),
                "parent_pattern_size": 2,
                "parent_pattern_rank": 6,
                "child_pattern": child,
                "child_pattern_size": 3,
                "child_pattern_rank": 1,
                "added_dimensions": "feature_b=above",
                "validated_edges": 12,
                "all_candidates": 20,
                "posterior_confidence": 0.55,
                "parent_posterior_confidence": 0.60,
                "incremental_confidence_gain": -0.05,
                "posterior_lift": 2.75,
                "parent_posterior_lift": 2.90,
                "incremental_lift_gain": -0.15,
                "support_reliability": 0.67,
                "pattern_score": 0.82,
                "parent_pattern_score": 0.85,
                "incremental_pattern_score_gain": -0.03,
            }
        ]
    )

    dominance = pd.concat(
        [
            dominance,
            additional_parent,
        ],
        ignore_index=True,
    )

    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=dominance,
    )

    assert not result["pattern"].eq(
        child
    ).any()

def test_select_does_not_treat_multi_dimension_pattern_without_parent_evidence_as_root(
) -> None:
    ranking = _pattern_ranking().copy()

    pattern = (
        "feature_x=high"
        "__feature_y=low"
    )

    ranking = pd.concat(
        [
            ranking,
            pd.DataFrame(
                [
                    {
                        "pattern_rank": 99,
                        "pattern_size": 2,
                        "pattern": pattern,
                        "validated_edges": 5,
                        "all_candidates": 10,
                        "posterior_confidence": 0.50,
                        "posterior_lift": 1.50,
                        "support_reliability": 0.60,
                        "pattern_score": 0.55,
                    }
                ]
            ),
        ],
        ignore_index=True,
    )

    selector = CanonicalPatternSelector()

    result = selector.select(
        pattern_ranking=ranking,
        pattern_dominance=_dominance(),
    )

    assert not result["pattern"].eq(
        pattern
    ).any()
