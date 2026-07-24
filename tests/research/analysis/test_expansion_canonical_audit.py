from __future__ import annotations

import pandas as pd

from src.research.analysis.expansion_canonical_audit import (
    ExpansionCanonicalAudit,
)


def test_audit_classifies_canonical_incremental() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__child",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                0.02,
            ],
            "stability_gain": [
                0.10,
            ],
            "incremental_edge_score": [
                0.12,
            ],
        }
    )

    result = ExpansionCanonicalAudit().audit(
        source
    )

    row = result.iloc[0]

    assert row["classification"] == (
        "canonical_incremental"
    )


def test_audit_classifies_stability_only() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__child",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                -0.01,
            ],
            "stability_gain": [
                0.20,
            ],
            "incremental_edge_score": [
                -0.01,
            ],
        }
    )

    result = ExpansionCanonicalAudit().audit(
        source
    )

    assert (
        result.iloc[0]["classification"]
        == "stability_only"
    )


def test_audit_classifies_dominated() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__child",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                -0.02,
            ],
            "stability_gain": [
                -0.05,
            ],
            "incremental_edge_score": [
                -0.07,
            ],
        }
    )

    result = ExpansionCanonicalAudit().audit(
        source
    )

    assert (
        result.iloc[0]["classification"]
        == "dominated"
    )
