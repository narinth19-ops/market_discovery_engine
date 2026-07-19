import pandas as pd

from src.research.reporting.baseline_attribution_report import (
    BaselineAttributionReport,
)


def test_attribution_maps_base_property():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "property_name": "VOLATILITY_HIGH_STATE",
                "market_state_definition": "atr_regime=high",
            }
        ]
    )

    edges = pd.DataFrame(
        [
            {
                "candidate": "atr_regime=high__breakout_strength_bucket=Q4",
                "forward_mean_r": 0.04,
                "forward_profit_factor": 1.09,
                "forward_sample_size": 1000,
            },
            {
                "candidate": "atr_regime=high__breakout_strength_bucket=Q3",
                "forward_mean_r": 0.03,
                "forward_profit_factor": 1.05,
                "forward_sample_size": 800,
            },
        ]
    )

    report = BaselineAttributionReport().build(
        validated_edges=edges,
        properties=properties,
    )

    row = report.iloc[0]

    assert row["property_id"] == "PROPERTY_001"
    assert row["edge_count"] == 2


def test_attribution_maps_nested_properties():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_001",
                "property_name": "VOLATILITY_HIGH_STATE",
                "market_state_definition": "atr_regime=high",
            },
            {
                "property_id": "PROPERTY_002",
                "property_name": "BREAKOUT_STRENGTH_Q4_STATE",
                "market_state_definition": (
                    "atr_regime=high + breakout_strength_bucket=Q4"
                ),
            },
        ]
    )

    edges = pd.DataFrame(
        [
            {
                "candidate": "atr_regime=high__breakout_strength_bucket=Q4",
                "forward_mean_r": 0.04,
                "forward_profit_factor": 1.09,
                "forward_sample_size": 1000,
            }
        ]
    )

    report = BaselineAttributionReport().build(
        validated_edges=edges,
        properties=properties,
    )

    assert set(report["property_id"]) == {
        "PROPERTY_001",
        "PROPERTY_002",
    }


def test_attribution_rank_orders_by_contribution():
    properties = pd.DataFrame(
        [
            {
                "property_id": "PROPERTY_A",
                "property_name": "A",
                "market_state_definition": "atr_regime=high",
            },
            {
                "property_id": "PROPERTY_B",
                "property_name": "B",
                "market_state_definition": "breakout_strength_bucket=Q4",
            },
        ]
    )

    edges = pd.DataFrame(
        [
            {
                "candidate": "atr_regime=high",
                "forward_mean_r": 0.01,
                "forward_profit_factor": 1.01,
                "forward_sample_size": 100,
            },
            {
                "candidate": "breakout_strength_bucket=Q4",
                "forward_mean_r": 0.05,
                "forward_profit_factor": 1.10,
                "forward_sample_size": 500,
            },
        ]
    )

    report = BaselineAttributionReport().build(
        validated_edges=edges,
        properties=properties,
    )

    assert report.iloc[0]["property_id"] == "PROPERTY_B"
