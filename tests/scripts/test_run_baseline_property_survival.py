import pandas as pd

from scripts.run_baseline_property_survival import (
    run,
)


def test_run_baseline_property_survival_creates_output(
    tmp_path,
):

    registry_path = tmp_path / "registry.csv"
    walk_forward_path = tmp_path / "walk_forward.csv"
    output_path = tmp_path / "output.csv"

    pd.DataFrame(
        {
            "property_id": [
                "PROPERTY_002",
            ],
            "property_name": [
                "BREAKOUT_STRENGTH_Q4_STATE",
            ],
            "representative_candidate": [
                "EDGE_Q4",
            ],
        }
    ).to_csv(
        registry_path,
        index=False,
    )

    pd.DataFrame(
        {
            "candidate": [
                "EDGE_Q4",
            ],
            "count": [
                100,
            ],
            "mean_r": [
                0.02,
            ],
            "test_year": [
                2020,
            ],
        }
    ).to_csv(
        walk_forward_path,
        index=False,
    )


    result = run(
        registry_path=registry_path,
        walk_forward_path=walk_forward_path,
        output_path=output_path,
    )


    assert output_path.exists()
    assert "property_id" in result.columns
    assert len(result) == 1
