from __future__ import annotations

import pandas as pd

from src.research.reporting.canonical_dependency_audit_report import (
    CanonicalDependencyAuditReportBuilder,
)


def test_builds_dependency_audit_report() -> None:
    dependency = pd.DataFrame(
        {
            "property_a": [
                "breakout_strength_bucket",
            ],
            "property_value_a": [
                "Q3",
            ],
            "property_b": [
                "parkinson_volatility_regime",
            ],
            "property_value_b": [
                "high",
            ],
            "relationship": [
                "STRUCTURAL_COMBINATION",
            ],
            "interaction_ratio": [
                0.527273,
            ],
            "mean_robustness": [
                61.232688,
            ],
        }
    )

    properties = pd.DataFrame(
        {
            "property": [
                "breakout_strength_bucket",
            ],
            "property_value": [
                "Q3",
            ],
            "cluster_count": [
                6,
            ],
            "family_count": [
                13,
            ],
            "mean_yearly_r": [
                0.030534,
            ],
            "mean_positive_year_ratio": [
                0.86,
            ],
            "mean_profit_factor": [
                1.068935,
            ],
        }
    )

    result = (
        CanonicalDependencyAuditReportBuilder()
        .build(
            dependency=dependency,
            properties=properties,
        )
    )

    row = result.iloc[0]

    assert row["classification"] == (
        "CORE_COMBINATION"
    )

    assert row["property_a"] == (
        "breakout_strength_bucket"
    )

    assert row["property_b"] == (
        "parkinson_volatility_regime"
    )


def test_returns_empty_schema_when_no_dependencies() -> None:
    dependency = pd.DataFrame(
        columns=[
            "property_a",
            "property_value_a",
            "property_b",
            "property_value_b",
            "relationship",
            "interaction_ratio",
            "mean_robustness",
        ]
    )

    properties = pd.DataFrame(
        columns=[
            "property",
            "property_value",
            "cluster_count",
            "family_count",
            "mean_yearly_r",
            "mean_positive_year_ratio",
            "mean_profit_factor",
        ]
    )

    result = (
        CanonicalDependencyAuditReportBuilder()
        .build(
            dependency=dependency,
            properties=properties,
        )
    )

    assert result.empty

    assert list(result.columns) == [
        "dependency_rank",
        "property_a",
        "property_value_a",
        "property_b",
        "property_value_b",
        "relationship",
        "cluster_support",
        "family_support",
        "interaction_ratio",
        "mean_robustness",
        "mean_yearly_r",
        "mean_positive_year_ratio",
        "mean_profit_factor",
        "dependency_score",
        "classification",
    ]


def test_ranks_higher_dependency_first() -> None:
    dependency = pd.DataFrame(
        {
            "property_a": [
                "a",
                "b",
            ],
            "property_value_a": [
                "1",
                "1",
            ],
            "property_b": [
                "x",
                "y",
            ],
            "property_value_b": [
                "1",
                "1",
            ],
            "relationship": [
                "AMPLIFIER",
                "STRUCTURAL_COMBINATION",
            ],
            "interaction_ratio": [
                0.2,
                0.8,
            ],
            "mean_robustness": [
                20.0,
                100.0,
            ],
        }
    )

    properties = pd.DataFrame(
        {
            "property": [
                "a",
                "b",
            ],
            "property_value": [
                "1",
                "1",
            ],
            "cluster_count": [
                1,
                3,
            ],
            "family_count": [
                2,
                5,
            ],
            "mean_yearly_r": [
                0.01,
                0.04,
            ],
            "mean_positive_year_ratio": [
                0.5,
                0.9,
            ],
            "mean_profit_factor": [
                1.01,
                1.08,
            ],
        }
    )

    result = (
        CanonicalDependencyAuditReportBuilder()
        .build(
            dependency=dependency,
            properties=properties,
        )
    )

    assert result.iloc[0]["relationship"] == (
        "STRUCTURAL_COMBINATION"
    )

    assert result.iloc[0]["dependency_rank"] == 1
