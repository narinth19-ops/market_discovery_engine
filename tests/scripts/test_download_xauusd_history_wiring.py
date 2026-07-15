import scripts.download_xauusd_history as runner


def test_build_provider_returns_twelve_data_provider():
    provider = runner.build_provider(
        api_key="test-key",
    )

    from src.datasource.twelve_data.provider import (
        TwelveDataProvider,
    )

    assert isinstance(
        provider,
        TwelveDataProvider,
    )


def test_build_writer_returns_duckdb_writer():
    writer = runner.build_writer()

    from src.datasource.writers.duckdb_writer import (
        DuckDBHistoricalBarWriter,
    )

    assert isinstance(
        writer,
        DuckDBHistoricalBarWriter,
    )
