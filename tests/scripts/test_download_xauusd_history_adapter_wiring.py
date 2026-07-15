import scripts.download_xauusd_history as runner

from src.datasource.twelve_data.historical_adapter import (
    TwelveDataHistoricalAdapter,
)


def test_build_adapter_returns_twelve_data_adapter():
    adapter = runner.build_adapter(
        api_key="test-key",
    )

    assert isinstance(
        adapter,
        TwelveDataHistoricalAdapter,
    )
