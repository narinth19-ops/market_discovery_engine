from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts import run_candidate_discovery


def test_export_interaction_survival_report(
    tmp_path: Path,
) -> None:
    report = pd.DataFrame(
        {
            "candidate": ["A"],
            "robustness_score": [1.5],
        }
    )

    output_path = (
        tmp_path
        / "interaction_survival_report.csv"
    )

    run_candidate_discovery.export_interaction_survival_report(
        report,
        output_path,
    )

    assert output_path.exists()

    actual = pd.read_csv(output_path)

    pd.testing.assert_frame_equal(
        actual,
        report,
    )
