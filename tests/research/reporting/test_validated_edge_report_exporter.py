from pathlib import Path

import pandas as pd

from src.research.reporting.validated_edge_report_exporter import (
    ValidatedEdgeReportExporter,
)


class StubValidatedEdgeReport:
    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {
                    "candidate": "session=London__atr_regime=high",
                    "classification": "VALIDATED_EDGE",
                    "final_score": 0.82,
                }
            ]
        )


def test_validated_edge_report_exporter_can_be_created() -> None:
    exporter = ValidatedEdgeReportExporter()

    assert isinstance(exporter, ValidatedEdgeReportExporter)


def test_export_writes_report_frame_to_csv(
    tmp_path: Path,
) -> None:
    report = StubValidatedEdgeReport()
    output_path = tmp_path / "validated_edge_report.csv"
    exporter = ValidatedEdgeReportExporter()

    exporter.export(
        report=report,
        output_path=output_path,
    )

    exported = pd.read_csv(output_path)

    assert output_path.exists()
    assert exported.to_dict(orient="records") == [
        {
            "candidate": "session=London__atr_regime=high",
            "classification": "VALIDATED_EDGE",
            "final_score": 0.82,
        }
    ]


def test_export_creates_parent_directory(
    tmp_path: Path,
) -> None:
    report = StubValidatedEdgeReport()
    output_path = (
        tmp_path
        / "nested"
        / "results"
        / "validated_edge_report.csv"
    )
    exporter = ValidatedEdgeReportExporter()

    exporter.export(
        report=report,
        output_path=output_path,
    )

    assert output_path.exists()
