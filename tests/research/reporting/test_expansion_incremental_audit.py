from __future__ import annotations

import pandas as pd
import pytest

from src.research.reporting.expansion_incremental_audit import (
    ExpansionIncrementalAudit,
)


def test_audit_classifies_incremental_edge() -> None:
    source = pd.DataFrame(
        {
            "candidate": ["child"],
            "base_candidate": ["parent"],
            "added_dimension": ["session"],
            "added_value": ["Asia"],
            "return_gain": [0.02],
            "profit_factor_gain": [0.05],
            "incremental_edge_score": [0.07],
            "base_stability_score": [0.5],
            "expansion_stability_score": [0.9],
            "stability_gain": [0.4],
            "base_count": [100],
            "expansion_count": [80],
        }
    )

    result = ExpansionIncrementalAudit().build(
        source
    )

    row = result.iloc[0]

    assert row["incremental_classification"] == (
        "strong_incremental_edge"
    )


def test_audit_calculates_sample_ratio() -> None:
    source = pd.DataFrame(
        {
            "candidate": ["child"],
            "base_candidate": ["parent"],
            "added_dimension": ["session"],
            "added_value": ["Asia"],
            "return_gain": [0.0],
            "profit_factor_gain": [0.0],
            "incremental_edge_score": [0.0],
            "base_stability_score": [0.5],
            "expansion_stability_score": [0.9],
            "stability_gain": [0.4],
            "base_count": [200],
            "expansion_count": [100],
        }
    )

    result = ExpansionIncrementalAudit().build(
        source
    )

    assert result.loc[0, "sample_ratio"] == pytest.approx(
        0.5
    )


def test_audit_rejects_missing_columns() -> None:
    source = pd.DataFrame(
        {
            "candidate": ["child"],
        }
    )

    with pytest.raises(
        ValueError,
        match="Missing required columns",
    ):
        ExpansionIncrementalAudit().build(
            source
        )
