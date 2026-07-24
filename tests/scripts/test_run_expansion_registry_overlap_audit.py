from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_expansion_registry_overlap_audit as runner


def test_run_generates_expansion_registry_overlap_audit(
    tmp_path: Path,
) -> None:
    survivor_path = (
        tmp_path
        / "expansion_survivor_registry.csv"
    )

    output_path = (
        tmp_path
        / "expansion_registry_overlap_audit.csv"
    )

    validated_path = (
        tmp_path
        / "validated_edge_registry.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high__parkinson_volatility_regime=high"
            ],
            "base_candidate": [
                "atr_regime=high"
            ],
            "return_gain": [
                0.01
            ],
            "incremental_edge_score": [
                0.02
            ],
            "expansion_stability_score": [
                0.9
            ],
            "classification": [
                "canonical_child"
            ],
        }
    ).to_csv(
        survivor_path,
        index=False,
    )

    pd.DataFrame(
        {
            "candidate": [
                "atr_regime=high"
            ],
        }
    ).to_csv(
        validated_path,
        index=False,
    )

    result = runner.run(
        survivor_path=survivor_path,
        validated_registry_path=validated_path,
        output_path=output_path,
    )

    assert output_path.exists()

    assert len(result) == 1

    assert "overlap_classification" in result.columns
