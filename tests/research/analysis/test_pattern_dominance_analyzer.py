import pandas as pd
import pytest

from src.research.analysis.pattern_dominance_analyzer import (
    PatternDominanceAnalyzer,
)


def _ranked_patterns() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "pattern_rank": [
                4,
                2,
                1,
                3,
            ],
            "pattern_size": [
                1,
                2,
                3,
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
            ],
            "validated_edges": [
                30,
                18,
                12,
                8,
            ],
            "all_candidates": [
                100,
                30,
                20,
                25,
            ],
            "posterior_confidence": [
                0.30,
                0.50,
                0.55,
                0.32,
            ],
            "posterior_lift": [
                1.50,
                2.50,
                2.75,
                1.60,
            ],
            "support_reliability": [
                0.91,
                0.75,
                0.67,
                0.71,
            ],
            "pattern_score": [
                0.40,
                0.75,
                0.82,
                0.50,
            ],
        }
    )


def test_analyze_returns_expected_columns() -> None:
    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(
        _ranked_patterns()
    )

    assert result.columns.tolist() == [
        "parent_pattern",
        "parent_pattern_size",
        "parent_pattern_rank",
        "child_pattern",
        "child_pattern_size",
        "child_pattern_rank",
        "added_dimensions",
        "validated_edges",
        "all_candidates",
        "posterior_confidence",
        "parent_posterior_confidence",
        "incremental_confidence_gain",
        "posterior_lift",
        "parent_posterior_lift",
        "incremental_lift_gain",
        "support_reliability",
        "pattern_score",
        "parent_pattern_score",
        "incremental_pattern_score_gain",
    ]


def test_analyze_detects_direct_parent_child_relationship() -> None:
    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(
        _ranked_patterns()
    )

    row = result.loc[
        result["child_pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].iloc[0]

    assert row["parent_pattern"] == "feature_a=high"
    assert row["added_dimensions"] == "feature_b=above"
    assert row["parent_pattern_size"] == 1
    assert row["child_pattern_size"] == 2


def test_analyze_uses_immediate_parent_only() -> None:
    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(
        _ranked_patterns()
    )

    grandchild = (
        "feature_a=high"
        "__feature_b=above"
        "__feature_c=Q3"
    )

    rows = result.loc[
        result["child_pattern"].eq(grandchild)
    ]

    assert len(rows) == 1
    assert rows.iloc[0]["parent_pattern"] == (
        "feature_a=high"
        "__feature_b=above"
    )
    assert rows.iloc[0]["added_dimensions"] == (
        "feature_c=Q3"
    )


def test_analyze_calculates_incremental_gains() -> None:
    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(
        _ranked_patterns()
    )

    row = result.loc[
        result["child_pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].iloc[0]

    assert row[
        "incremental_confidence_gain"
    ] == pytest.approx(0.20)

    assert row[
        "incremental_lift_gain"
    ] == pytest.approx(1.00)

    assert row[
        "incremental_pattern_score_gain"
    ] == pytest.approx(0.35)


def test_analyze_excludes_unrelated_patterns() -> None:
    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(
        _ranked_patterns()
    )

    unrelated = "feature_d=low__feature_e=normal"

    assert not result["child_pattern"].eq(
        unrelated
    ).any()

    assert not result["parent_pattern"].eq(
        unrelated
    ).any()


def test_analyze_canonicalizes_component_order() -> None:
    frame = _ranked_patterns().copy()

    frame.loc[
        frame["pattern"].eq(
            "feature_a=high__feature_b=above"
        ),
        "pattern",
    ] = "feature_b=above__feature_a=high"

    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(frame)

    row = result.loc[
        result["child_pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].iloc[0]

    assert row["parent_pattern"] == "feature_a=high"
    assert row["added_dimensions"] == "feature_b=above"


def test_analyze_rejects_empty_pattern_ranking() -> None:
    analyzer = PatternDominanceAnalyzer()

    with pytest.raises(
        ValueError,
        match="must not be empty",
    ):
        analyzer.analyze(
            _ranked_patterns().iloc[0:0]
        )


def test_analyze_rejects_missing_required_columns() -> None:
    analyzer = PatternDominanceAnalyzer()

    with pytest.raises(
        ValueError,
        match="missing required columns",
    ):
        analyzer.analyze(
            pd.DataFrame(
                {
                    "pattern": [
                        "feature_a=high",
                    ],
                }
            )
        )


def test_analyze_removes_locked_base_filter_before_parent_resolution(
) -> None:
    frame = _ranked_patterns().copy()

    frame.loc[
        frame["pattern"].eq(
            "feature_a=high"
        ),
        "pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
    )

    frame.loc[
        frame["pattern"].eq(
            "feature_a=high__feature_b=above"
        ),
        "pattern",
    ] = (
        "locked_regime=high"
        "__feature_a=high"
        "__feature_b=above"
    )

    analyzer = PatternDominanceAnalyzer(
        base_filters={
            "locked_regime": "high",
        }
    )

    result = analyzer.analyze(frame)

    row = result.loc[
        result["child_pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].iloc[0]

    assert row["parent_pattern"] == "feature_a=high"
    assert row["added_dimensions"] == "feature_b=above"
    assert row["parent_pattern_size"] == 1
    assert row["child_pattern_size"] == 2


def test_analyze_collapses_duplicate_normalized_pattern_identity(
) -> None:
    frame = _ranked_patterns().copy()

    duplicate = frame.loc[
        frame["pattern"].eq(
            "feature_a=high__feature_b=above"
        )
    ].copy()

    duplicate.loc[
        :,
        "pattern_rank",
    ] = 99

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

    frame = pd.concat(
        [
            frame,
            duplicate,
        ],
        ignore_index=True,
    )

    analyzer = PatternDominanceAnalyzer(
        base_filters={
            "locked_regime": "high",
        }
    )

    result = analyzer.analyze(frame)

    assert (
        result["child_pattern"]
        == "feature_a=high__feature_b=above"
    ).sum() == 1

def test_analyze_emits_all_immediate_parent_relationships(
) -> None:
    frame = _ranked_patterns().copy()

    additional_parents = pd.DataFrame(
        [
            {
                "pattern_rank": 5,
                "pattern_size": 2,
                "pattern": (
                    "feature_a=high"
                    "__feature_c=Q3"
                ),
                "validated_edges": 15,
                "all_candidates": 25,
                "posterior_confidence": 0.45,
                "posterior_lift": 2.10,
                "support_reliability": 0.70,
                "pattern_score": 0.68,
            },
            {
                "pattern_rank": 6,
                "pattern_size": 2,
                "pattern": (
                    "feature_b=above"
                    "__feature_c=Q3"
                ),
                "validated_edges": 14,
                "all_candidates": 24,
                "posterior_confidence": 0.48,
                "posterior_lift": 2.20,
                "support_reliability": 0.69,
                "pattern_score": 0.70,
            },
        ]
    )

    frame = pd.concat(
        [
            frame,
            additional_parents,
        ],
        ignore_index=True,
    )

    analyzer = PatternDominanceAnalyzer()

    result = analyzer.analyze(frame)

    child = (
        "feature_a=high"
        "__feature_b=above"
        "__feature_c=Q3"
    )

    rows = result.loc[
        result["child_pattern"].eq(child)
    ].sort_values(
        "parent_pattern"
    )

    assert rows[
        "parent_pattern"
    ].tolist() == [
        "feature_a=high__feature_b=above",
        "feature_a=high__feature_c=Q3",
        "feature_b=above__feature_c=Q3",
    ]

    assert dict(
        zip(
            rows["parent_pattern"],
            rows["added_dimensions"],
            strict=True,
        )
    ) == {
        (
            "feature_a=high"
            "__feature_b=above"
        ): "feature_c=Q3",
        (
            "feature_a=high"
            "__feature_c=Q3"
        ): "feature_b=above",
        (
            "feature_b=above"
            "__feature_c=Q3"
        ): "feature_a=high",
    }
