import pandas as pd

from src.research.reporting.edge_stability_report import (
    EdgeStabilityReport,
)


def test_edge_stability_report_contract():

    frame = pd.DataFrame(
        {
            "candidate": [
                "EDGE_001",
            ],
            "survival_ratio": [
                0.8,
            ],
            "stability_score": [
                0.75,
            ],
        }
    )

    report = EdgeStabilityReport(
        frame
    )

    output = report.to_frame()

    assert isinstance(
        output,
        pd.DataFrame,
    )

    assert (
        output.iloc[0]["candidate"]
        == "EDGE_001"
    )

    assert (
        output.iloc[0]["survival_ratio"]
        == 0.8
    )
