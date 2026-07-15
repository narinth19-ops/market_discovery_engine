import duckdb

from scripts.run_dataset_coverage_report import (
    build_analyzer,
)

from src.datasource.validation.analyzer import (
    DatasetCoverageAnalyzer,
)


def test_build_analyzer_returns_dataset_analyzer(
    monkeypatch,
):

    connection = duckdb.connect(
        ":memory:"
    )

    monkeypatch.setattr(
        "scripts.run_dataset_coverage_report.duckdb.connect",
        lambda *args, **kwargs: connection,
    )

    analyzer = build_analyzer()

    assert isinstance(
        analyzer,
        DatasetCoverageAnalyzer,
    )
