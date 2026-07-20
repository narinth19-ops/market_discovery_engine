import pandas as pd

from src.research.robustness.property_survival import (
    MarketPropertySurvivalAnalyzer,
)


def test_property_survival_maps_property_to_candidate():

    properties = pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_002",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q4_STATE",
            ],
            "representative_candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4",
                "atr_regime=high__breakout_strength_bucket=Q4",
            ],
            "test_year": [
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                0.03,
            ],
            "count": [
                100,
                120,
            ],
        }
    )

    result = (
        MarketPropertySurvivalAnalyzer()
        .analyze(
            properties,
            walk_forward,
        )
    )

    row = result.iloc[0]

    assert row["property_id"] == "PROPERTY_002"
    assert row["years_tested"] == 2
    assert row["survival_ratio"] == 1.0


def test_property_survival_maps_property_family_candidates():

    properties = pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_002",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q4_STATE",
            ],
            "representative_candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4__pdh_distance_bucket=below",
                "atr_regime=high__breakout_strength_bucket=Q4__pdl_distance_bucket=above",
                "atr_regime=high__breakout_strength_bucket=Q3",
            ],
            "test_year": [
                2019,
                2020,
                2021,
            ],
            "mean_r": [
                0.02,
                0.03,
                0.01,
            ],
            "count": [
                100,
                120,
                200,
            ],
        }
    )

    result = (
        MarketPropertySurvivalAnalyzer()
        .analyze(
            properties,
            walk_forward,
        )
    )

    row = result.iloc[0]

    assert row["property_id"] == "PROPERTY_002"
    assert row["years_tested"] == 2
    assert row["survival_ratio"] == 1.0


def test_property_survival_matches_unordered_candidate_family():

    properties = pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_003",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q3_STATE",
            ],
            "representative_candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__pdh_distance_bucket=below__breakout_strength_bucket=Q3",
                "session=Asia__atr_regime=high__breakout_strength_bucket=Q3",
            ],
            "test_year": [
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                0.03,
            ],
            "count": [
                100,
                120,
            ],
        }
    )

    result = (
        MarketPropertySurvivalAnalyzer()
        .analyze(
            properties,
            walk_forward,
        )
    )

    row = result.iloc[0]

    assert row["years_tested"] == 2


def test_property_survival_rejects_partial_property_match():

    properties = pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_002",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q4_STATE",
            ],
            "representative_candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q3",
                "breakout_strength_bucket=Q4",
            ],
            "test_year": [
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                0.03,
            ],
            "count": [
                100,
                120,
            ],
        }
    )

    result = (
        MarketPropertySurvivalAnalyzer()
        .analyze(
            properties,
            walk_forward,
        )
    )

    assert result.empty


def test_property_survival_counts_years_not_candidate_rows():

    properties = pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_002",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q4_STATE",
            ],
            "representative_candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4",
            ],
        }
    )

    walk_forward = pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__breakout_strength_bucket=Q4__pdh_distance_bucket=below",
                "atr_regime=high__breakout_strength_bucket=Q4__pdl_distance_bucket=above",
                "atr_regime=high__breakout_strength_bucket=Q4__pdh_distance_bucket=below",
            ],
            "test_year": [
                2019,
                2019,
                2020,
            ],
            "mean_r": [
                0.02,
                0.03,
                0.01,
            ],
            "count": [
                100,
                120,
                90,
            ],
        }
    )

    result = (
        MarketPropertySurvivalAnalyzer()
        .analyze(
            properties,
            walk_forward,
        )
    )

    row = result.iloc[0]

    assert row["years_tested"] == 2
