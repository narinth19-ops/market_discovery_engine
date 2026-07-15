import duckdb


DATABASE_PATH = "database/market.duckdb"

from src.datasource.validation.analyzer import (
    DatasetCoverageAnalyzer,
)



def build_analyzer():
    connection = duckdb.connect(
        "database/market.duckdb"
    )

    return DatasetCoverageAnalyzer(
        connection
    )


def build_report(
    *,
    analyzer,
    symbol: str,
    timeframe: str,
    source: str,
):
    return analyzer.analyze(
        symbol=symbol,
        timeframe=timeframe,
        source=source,
    )



def format_report(
    report,
) -> str:
    return (
        "Dataset Coverage Report\n"
        f"Symbol: {report.symbol}\n"
        f"Timeframe: {report.timeframe}\n"
        f"Source: {report.source}\n"
        f"Rows: {report.row_count}\n"
        f"Coverage: {report.coverage_ratio}\n"
        f"Missing intervals: {len(report.missing_intervals)}"
    )


def main():

    analyzer = build_analyzer()

    report = build_report(
        analyzer=analyzer,
        symbol="XAUUSD",
        timeframe="1h",
        source="twelve_data",
    )

    print(
        format_report(report)
    )


if __name__ == "__main__":
    main()
