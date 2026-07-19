import pandas as pd
import pytest

from src.research.reporting.baseline_marginal_attribution import (
    BaselineMarginalAttributionReport,
)


def test_marginal_attribution_detects_parent_property():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "property_name": "VOLATILITY_HIGH_STATE",
                "market_state_definition": "atr_regime=high",
                "evidence_level": "BASE_STATE",
            },
            {
                "property_id": "PROPERTY_002",
                "property_name": "BREAKOUT_Q4",
                "market_state_definition": (
                    "atr_regime=high + breakout_strength_bucket=Q4"
                ),
                "evidence_level": "STRONG_INCREMENT",
            },
        ]
    )

    attribution = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "mean_forward_r": 0.03,
                "mean_profit_factor": 1.05,
                "total_forward_samples": 1000,
            },
            {
                "property_id": "PROPERTY_002",
                "mean_forward_r": 0.04,
                "mean_profit_factor": 1.10,
                "total_forward_samples": 500,
            },
        ]
    )

    report = BaselineMarginalAttributionReport().build(
        properties=properties,
        attribution=attribution,
    )

    row = report.to_frame()

    q4 = row[
        row["property_id"] == "PROPERTY_002"
    ].iloc[0]

    assert q4["parent_property_id"] == "PROPERTY_001"
    assert q4["delta_forward_r"] == pytest.approx(0.01)


def test_marginal_attribution_marks_redundant_child():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "property_name": "VOLATILITY_HIGH_STATE",
                "market_state_definition": "atr_regime=high",
                "evidence_level": "BASE_STATE",
            },
            {
                "property_id": "PROPERTY_003",
                "property_name": "BREAKOUT_Q3",
                "market_state_definition": (
                    "atr_regime=high + breakout_strength_bucket=Q3"
                ),
                "evidence_level": "WEAK_INCREMENT",
            },
        ]
    )

    attribution = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "mean_forward_r": 0.04,
                "mean_profit_factor": 1.10,
                "total_forward_samples": 1000,
            },
            {
                "property_id": "PROPERTY_003",
                "mean_forward_r": 0.03,
                "mean_profit_factor": 1.05,
                "total_forward_samples": 500,
            },
        ]
    )

    report = BaselineMarginalAttributionReport().build(
        properties=properties,
        attribution=attribution,
    ).to_frame()

    row = report[
        report["property_id"] == "PROPERTY_003"
    ].iloc[0]

    assert row["parent_property_id"] == "PROPERTY_001"
    assert row["classification"] == "REDUNDANT"


def test_marginal_attribution_marks_unresolved_property():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_005",
                "property_name": "PRICE_LOCATION_CONTEXT",
                "market_state_definition": (
                    "previous_day_high_low_distance_context"
                ),
                "evidence_level": "CONTEXT_MODIFIER",
            },
        ]
    )

    attribution = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_005",
                "mean_forward_r": 0.03,
                "mean_profit_factor": 1.05,
                "total_forward_samples": 200,
            },
        ]
    )

    report = BaselineMarginalAttributionReport().build(
        properties=properties,
        attribution=attribution,
    ).to_frame()

    row = report.iloc[0]

    assert row["classification"] == "BASE"
