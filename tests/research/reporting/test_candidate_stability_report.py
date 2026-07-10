from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.research.reporting.candidate_stability_report import (
    CandidateStabilityReport,
)


class StubStabilityAnalyzer:
    def __init__(self) -> None:
        self.received: pd.DataFrame | None = None

    def analyze(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        self.received = df.copy(deep=True)

        return pd.DataFrame(
            {
                "candidate": ["London|high"],
                "fold_count": [4],
                "positive_fold_ratio": [0.75],
                "stability_score": [0.75],
            }
        )


def test_generate_reads_input_calls_analyzer_and_writes_output(
    tmp_path: Path,
) -> None:
    input_path = tmp_path / "candidate_discovery_walk_forward.csv"
    output_path = tmp_path / "candidate_stability.csv"

    source = pd.DataFrame(
        {
            "candidate": [
                "London|high",
                "London|high",
            ],
            "fold": [1, 2],
            "mean_outcome": [0.10, 0.20],
            "sample_count": [100, 120],
        }
    )

    source.to_csv(
        input_path,
        index=False,
    )

    analyzer = StubStabilityAnalyzer()

    report = CandidateStabilityReport(
        analyzer=analyzer,
    )

    result = report.generate(
        input_path=input_path,
        output_path=output_path,
    )

    assert analyzer.received is not None

    pd.testing.assert_frame_equal(
        analyzer.received,
        source,
    )

    assert output_path.exists()

    written = pd.read_csv(output_path)

    pd.testing.assert_frame_equal(
        written,
        result,
    )

    assert list(result.columns) == [
        "candidate",
        "fold_count",
        "positive_fold_ratio",
        "stability_score",
    ]


def test_generate_creates_output_parent_directory(
    tmp_path: Path,
) -> None:
    input_path = tmp_path / "input.csv"
    output_path = (
        tmp_path
        / "nested"
        / "reports"
        / "candidate_stability.csv"
    )

    pd.DataFrame(
        {
            "candidate": ["London|high"],
            "fold": [1],
            "mean_outcome": [0.10],
            "sample_count": [100],
        }
    ).to_csv(
        input_path,
        index=False,
    )

    report = CandidateStabilityReport(
        analyzer=StubStabilityAnalyzer(),
    )

    report.generate(
        input_path=input_path,
        output_path=output_path,
    )

    assert output_path.exists()


def test_generate_rejects_missing_input_file(
    tmp_path: Path,
) -> None:
    report = CandidateStabilityReport(
        analyzer=StubStabilityAnalyzer(),
    )

    with pytest.raises(
        FileNotFoundError,
        match="Input file does not exist",
    ):
        report.generate(
            input_path=tmp_path / "missing.csv",
            output_path=tmp_path / "output.csv",
        )


def test_generate_rejects_input_directory(
    tmp_path: Path,
) -> None:
    report = CandidateStabilityReport(
        analyzer=StubStabilityAnalyzer(),
    )

    with pytest.raises(
        ValueError,
        match="Input path must be a file",
    ):
        report.generate(
            input_path=tmp_path,
            output_path=tmp_path / "output.csv",
        )


def test_generate_does_not_modify_source_file(
    tmp_path: Path,
) -> None:
    input_path = tmp_path / "input.csv"
    output_path = tmp_path / "output.csv"

    source = pd.DataFrame(
        {
            "candidate": ["London|high"],
            "fold": [1],
            "mean_outcome": [0.10],
            "sample_count": [100],
        }
    )

    source.to_csv(
        input_path,
        index=False,
    )

    original_content = input_path.read_text()

    report = CandidateStabilityReport(
        analyzer=StubStabilityAnalyzer(),
    )

    report.generate(
        input_path=input_path,
        output_path=output_path,
    )

    assert input_path.read_text() == original_content
