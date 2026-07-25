from __future__ import annotations

import pandas as pd

from src.research.analysis.canonical_property_dependency_map import (
    CanonicalPropertyDependencyMap,
)


def test_builds_amplifier_dependency_from_interaction() -> None:
    attribution = pd.DataFrame(
        {
            "property": [
                "parkinson_volatility_regime",
                "breakout_strength_bucket",
            ],
            "property_value": [
                "high",
                "Q3",
            ],
            "canonical_role": [
                "AMPLIFIER",
                "PRIMARY_EDGE",
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "parkinson_volatility_regime=high",
            ],
            "feature_b": [
                "breakout_strength_bucket=Q3",
            ],
            "significant_ratio": [
                0.928571,
            ],
            "mean_robustness": [
                124.32,
            ],
        }
    )

    result = CanonicalPropertyDependencyMap().build(
        attribution=attribution,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["relationship"] == "STRUCTURAL_COMBINATION"
    assert row["property_a"] == (
        "parkinson_volatility_regime"
    )
    assert row["property_b"] == (
        "breakout_strength_bucket"
    )


def test_builds_location_pair_dependency() -> None:
    attribution = pd.DataFrame(
        {
            "property": [
                "pdh_distance_bucket",
                "pdl_distance_bucket",
            ],
            "property_value": [
                "below",
                "above",
            ],
            "canonical_role": [
                "LOCATION_FILTER",
                "LOCATION_FILTER",
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "pdh_distance_bucket=below",
            ],
            "feature_b": [
                "pdl_distance_bucket=above",
            ],
            "significant_ratio": [
                0.484375,
            ],
            "mean_robustness": [
                98.34,
            ],
        }
    )

    result = CanonicalPropertyDependencyMap().build(
        attribution=attribution,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["relationship"] == (
        "LOCATION_PAIR"
    )


def test_builds_structural_combination_dependency() -> None:
    attribution = pd.DataFrame(
        {
            "property": [
                "breakout_strength_bucket",
                "parkinson_volatility_regime",
            ],
            "property_value": [
                "Q3",
                "high",
            ],
            "canonical_role": [
                "PRIMARY_EDGE",
                "AMPLIFIER",
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "breakout_strength_bucket=Q3",
            ],
            "feature_b": [
                "parkinson_volatility_regime=high",
            ],
            "significant_ratio": [
                0.527273,
            ],
            "mean_robustness": [
                61.23,
            ],
        }
    )

    result = CanonicalPropertyDependencyMap().build(
        attribution=attribution,
        interaction=interaction,
    )

    row = result.iloc[0]

    assert row["relationship"] == (
        "STRUCTURAL_COMBINATION"
    )


def test_returns_empty_schema_when_no_dependency_matches() -> None:
    attribution = pd.DataFrame(
        {
            "property": [
                "session",
            ],
            "property_value": [
                "Asia",
            ],
            "canonical_role": [
                "CONTEXT",
            ],
        }
    )

    interaction = pd.DataFrame(
        {
            "feature_a": [
                "session=Asia",
            ],
            "feature_b": [
                "weekday=Monday",
            ],
            "significant_ratio": [
                0.5,
            ],
            "mean_robustness": [
                10.0,
            ],
        }
    )

    result = CanonicalPropertyDependencyMap().build(
        attribution=attribution,
        interaction=interaction,
    )

    assert result.empty

    assert list(result.columns) == [
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "relationship",
        "interaction_ratio",
        "mean_robustness",
        "reason",
    ]
