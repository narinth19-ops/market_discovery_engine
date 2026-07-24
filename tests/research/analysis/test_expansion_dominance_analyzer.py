from __future__ import annotations

import pandas as pd

from src.research.analysis.expansion_dominance_analyzer import (
    ExpansionDominanceAnalyzer,
)


def test_analyzer_keeps_canonical_child() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__A",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                0.02,
            ],
            "incremental_edge_score": [
                0.03,
            ],
            "expansion_stability_score": [
                0.9,
            ],
        }
    )

    result = ExpansionDominanceAnalyzer().analyze(
        source
    )

    assert (
        result.iloc[0]["classification"]
        == "canonical_child"
    )


def test_analyzer_rejects_parent_dominated_child() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__A",
            ],
            "base_candidate": [
                "parent",
            ],
            "return_gain": [
                -0.01,
            ],
            "incremental_edge_score": [
                -0.02,
            ],
            "expansion_stability_score": [
                0.8,
            ],
        }
    )

    result = ExpansionDominanceAnalyzer().analyze(
        source
    )

    assert (
        result.iloc[0]["classification"]
        == "dominated_by_parent"
    )


def test_analyzer_rejects_lower_score_sibling() -> None:
    source = pd.DataFrame(
        {
            "candidate": [
                "parent__A",
                "parent__B",
            ],
            "base_candidate": [
                "parent",
                "parent",
            ],
            "return_gain": [
                0.03,
                0.01,
            ],
            "incremental_edge_score": [
                0.04,
                0.01,
            ],
            "expansion_stability_score": [
                0.9,
                0.7,
            ],
        }
    )

    result = ExpansionDominanceAnalyzer().analyze(
        source
    )

    row = result[
        result["candidate"] == "parent__B"
    ].iloc[0]

    assert (
        row["classification"]
        == "dominated_by_sibling"
    )
