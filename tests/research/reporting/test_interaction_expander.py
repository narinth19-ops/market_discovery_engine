from __future__ import annotations

import pandas as pd
import pytest

from src.research.reporting.interaction_expander import (
    InteractionExpander,
    InteractionExpansionConfig,
)


def make_candidate_stability() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=NewYork",
                "weekday=Monday",
                "weekday=Tuesday",
                "atr_regime=high",
                "atr_regime=mid",
                "month=January",
                "month=February",
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
                (
                    "session=NewYork__weekday=Tuesday"
                    "__atr_regime=mid"
                ),
            ],
            "stability_score": [
                0.60,
                0.55,
                0.50,
                0.45,
                0.65,
                0.40,
                0.35,
                0.30,
                0.90,
                0.80,
            ],
        }
    )


def make_three_way_summary() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
                (
                    "session=NewYork__weekday=Tuesday"
                    "__atr_regime=mid"
                ),
            ],
            "rank": [1, 2],
            "stability_score": [0.90, 0.80],
        }
    )


def test_expand_adds_unused_dimension_values() -> None:
    expander = InteractionExpander(
        InteractionExpansionConfig(
            max_base_candidates=10,
        )
    )

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    expected_candidates = {
        (
            "atr_regime=high__month=January"
            "__session=London__weekday=Monday"
        ),
        (
            "atr_regime=high__month=February"
            "__session=London__weekday=Monday"
        ),
        (
            "atr_regime=mid__month=January"
            "__session=NewYork__weekday=Tuesday"
        ),
        (
            "atr_regime=mid__month=February"
            "__session=NewYork__weekday=Tuesday"
        ),
    }

    assert set(result["candidate"]) == expected_candidates


def test_expand_does_not_reuse_existing_dimensions() -> None:
    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    assert set(result["added_dimension"]) == {"month"}

    assert not result["candidate"].str.contains(
        "session=London__session="
    ).any()

    assert not result["candidate"].str.contains(
        "weekday=Monday__weekday="
    ).any()


def test_expand_preserves_source_metadata() -> None:
    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    london_rows = result[
        result["base_candidate"]
        == "atr_regime=high__session=London__weekday=Monday"
    ]

    assert len(london_rows) == 2
    assert set(london_rows["base_rank"]) == {1}
    assert set(london_rows["base_stability_score"]) == {0.90}


def test_expand_limits_number_of_base_candidates() -> None:
    expander = InteractionExpander(
        InteractionExpansionConfig(
            max_base_candidates=1,
        )
    )

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    assert set(result["base_candidate"]) == {
        "atr_regime=high__session=London__weekday=Monday"
    }

    assert len(result) == 2


def test_expand_ignores_non_three_way_candidates() -> None:
    summary = pd.DataFrame(
        {
            "candidate": [
                "session=London__weekday=Monday",
                (
                    "session=London__weekday=Monday"
                    "__atr_regime=high"
                ),
            ],
            "rank": [1, 2],
            "stability_score": [0.95, 0.90],
        }
    )

    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=summary,
    )

    assert set(result["base_candidate"]) == {
        "atr_regime=high__session=London__weekday=Monday"
    }


def test_expand_ignores_candidates_missing_from_stability_report() -> None:
    summary = pd.DataFrame(
        {
            "candidate": [
                (
                    "session=Asia__weekday=Friday"
                    "__atr_regime=low"
                ),
            ],
            "rank": [1],
            "stability_score": [0.99],
        }
    )

    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=summary,
    )

    assert result.empty


def test_expand_returns_deterministic_column_order() -> None:
    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    assert list(result.columns) == [
        "candidate",
        "expanded_filter",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_rank",
        "base_stability_score",
    ]


def test_expand_returns_empty_frame_with_expected_schema() -> None:
    expander = InteractionExpander()

    summary = pd.DataFrame(
        {
            "candidate": [],
            "rank": [],
            "stability_score": [],
        }
    )

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=summary,
    )

    assert result.empty

    assert list(result.columns) == [
        "candidate",
        "expanded_filter",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_rank",
        "base_stability_score",
    ]


def test_expand_rejects_missing_candidate_column() -> None:
    expander = InteractionExpander()

    with pytest.raises(
        ValueError,
        match="candidate_stability is missing required columns",
    ):
        expander.expand(
            candidate_stability=pd.DataFrame(
                {
                    "stability_score": [0.8],
                }
            ),
            three_way_summary=make_three_way_summary(),
        )


def test_expand_rejects_invalid_candidate_component() -> None:
    stability = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "invalid-component",
            ],
            "stability_score": [0.8, 0.7],
        }
    )

    expander = InteractionExpander()

    with pytest.raises(
        ValueError,
        match="Invalid candidate component",
    ):
        expander.expand(
            candidate_stability=stability,
            three_way_summary=make_three_way_summary(),
        )


def test_expand_deduplicates_generated_candidates() -> None:
    summary = pd.concat(
        [
            make_three_way_summary().iloc[[0]],
            make_three_way_summary().iloc[[0]],
        ],
        ignore_index=True,
    )

    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=summary,
    )

    assert len(result) == 2
    assert result["candidate"].is_unique


def test_expand_exposes_expanded_filter_for_walk_forward_adapter() -> None:
    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
    )

    candidate = (
        "atr_regime=high__month=January"
        "__session=London__weekday=Monday"
    )

    row = result.loc[
        result["candidate"] == candidate
    ].iloc[0]

    assert row["expanded_filter"] == {
        "session": "London",
        "weekday": "Monday",
        "atr_regime": "high",
        "month": "January",
    }


def test_expand_uses_external_dimension_universe() -> None:
    expander = InteractionExpander()

    result = expander.expand(
        candidate_stability=make_candidate_stability(),
        three_way_summary=make_three_way_summary(),
        dimension_universe={
            "range_compression_regime": (
                "compressed",
                "normal",
                "expanded",
            ),
        },
    )

    assert (
        "atr_regime=high__range_compression_regime=expanded"
        "__session=London__weekday=Monday"
    ) in set(result["candidate"])

    assert "range_compression_regime" in set(
        result["added_dimension"]
    )


def make_selected_expansion_proposals() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "proposal_rank": [
                1,
                2,
                3,
            ],
            "candidate": [
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                ),
                (
                    "atr_regime=high"
                    "__pdh_distance_bucket=above"
                    "__session=Asia"
                ),
                (
                    "atr_regime=high"
                    "__breakout_strength_bucket=Q4"
                    "__range_compression_regime=normal"
                ),
            ],
            "priority_score": [
                0.72,
                0.69,
                0.68,
            ],
            "recommended_dimension": [
                "breakout_strength_bucket",
                "weekday",
                "session",
            ],
            "recommended_value": [
                "Q4",
                "Wednesday",
                "Asia",
            ],
        }
    )


def test_expand_selected_proposals_uses_only_recommended_values() -> None:
    expander = InteractionExpander()

    result = expander.expand_selected_proposals(
        proposals=make_selected_expansion_proposals(),
    )

    assert set(result["candidate"]) == {
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
            "__pdh_distance_bucket=above"
            "__session=Asia"
        ),
        (
            "atr_regime=high"
            "__pdh_distance_bucket=above"
            "__session=Asia"
            "__weekday=Wednesday"
        ),
        (
            "atr_regime=high"
            "__breakout_strength_bucket=Q4"
            "__range_compression_regime=normal"
            "__session=Asia"
        ),
    }

    assert set(
        zip(
            result["added_dimension"],
            result["added_value"],
            strict=True,
        )
    ) == {
        (
            "breakout_strength_bucket",
            "Q4",
        ),
        (
            "weekday",
            "Wednesday",
        ),
        (
            "session",
            "Asia",
        ),
    }


def test_expand_selected_proposals_preserves_selector_priority() -> None:
    expander = InteractionExpander()

    result = expander.expand_selected_proposals(
        proposals=make_selected_expansion_proposals(),
    )

    assert list(result["base_rank"]) == [
        1,
        2,
        3,
    ]

    assert list(result["base_stability_score"]) == [
        0.72,
        0.69,
        0.68,
    ]


def test_expand_selected_proposals_rejects_used_dimension() -> None:
    proposals = make_selected_expansion_proposals()

    proposals.loc[
        0,
        "recommended_dimension",
    ] = "session"

    proposals.loc[
        0,
        "recommended_value",
    ] = "London"

    expander = InteractionExpander()

    with pytest.raises(
        ValueError,
        match=(
            "recommended dimension already exists "
            "in base candidate"
        ),
    ):
        expander.expand_selected_proposals(
            proposals=proposals,
        )


def test_expand_selected_proposals_rejects_missing_columns() -> None:
    expander = InteractionExpander()

    with pytest.raises(
        ValueError,
        match=(
            "proposals is missing required columns"
        ),
    ):
        expander.expand_selected_proposals(
            proposals=pd.DataFrame(
                {
                    "candidate": [
                        (
                            "atr_regime=high"
                            "__session=Asia"
                            "__weekday=Wednesday"
                        )
                    ],
                }
            ),
        )


def test_expand_selected_proposals_returns_empty_schema() -> None:
    expander = InteractionExpander()

    result = expander.expand_selected_proposals(
        proposals=pd.DataFrame(
            columns=[
                "proposal_rank",
                "candidate",
                "priority_score",
                "recommended_dimension",
                "recommended_value",
            ]
        ),
    )

    assert result.empty

    assert list(result.columns) == [
        "candidate",
        "expanded_filter",
        "base_candidate",
        "added_dimension",
        "added_value",
        "base_rank",
        "base_stability_score",
    ]


def test_expand_selected_proposals_deduplicates_canonical_permutations() -> None:
    proposals = pd.DataFrame(
        {
            "proposal_rank": [1, 2],
            "candidate": [
                (
                    "atr_regime=high"
                    "__session=Asia"
                    "__pdl_distance_bucket=above"
                ),
                (
                    "pdl_distance_bucket=above"
                    "__atr_regime=high"
                    "__session=Asia"
                ),
            ],
            "priority_score": [0.72, 0.70],
            "recommended_dimension": [
                "breakout_strength_bucket",
                "breakout_strength_bucket",
            ],
            "recommended_value": ["Q4", "Q4"],
        }
    )

    result = InteractionExpander().expand_selected_proposals(
        proposals=proposals,
    )

    assert len(result) == 1
    assert result.iloc[0]["candidate"] == (
        "atr_regime=high"
        "__breakout_strength_bucket=Q4"
        "__pdl_distance_bucket=above"
        "__session=Asia"
    )


def test_expand_returns_canonical_base_candidate() -> None:
    import pandas as pd

    from src.research.reporting.interaction_expander import (
        InteractionExpander,
    )

    candidate_stability = pd.DataFrame(
        {
            "candidate": [
                "session=London__parkinson_volatility_regime=high__weekday=Wednesday",
            ],
            "stability_score": [
                0.9,
            ],
        }
    )

    three_way_summary = pd.DataFrame(
        {
            "candidate": [
                "session=London__parkinson_volatility_regime=high__weekday=Wednesday",
            ],
            "rank": [
                1,
            ],
            "stability_score": [
                0.9,
            ],
        }
    )

    result = InteractionExpander().expand(
        candidate_stability=candidate_stability,
        three_way_summary=three_way_summary,
        dimension_universe={
            "breakout_strength_bucket": (
                "Q3",
            ),
        },
    )

    row = result.iloc[0]

    assert row["base_candidate"] == (
        "parkinson_volatility_regime=high"
        "__session=London"
        "__weekday=Wednesday"
    )
