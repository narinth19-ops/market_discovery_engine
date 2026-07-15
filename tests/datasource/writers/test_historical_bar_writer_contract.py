from src.datasource.providers.market_bar import MarketBar
from src.datasource.writers.base import HistoricalBarWriter


class StubHistoricalBarWriter:
    def __init__(self) -> None:
        self.written_bars: list[MarketBar] = []

    def write_bars(
        self,
        bars: list[MarketBar],
    ) -> None:
        self.written_bars.extend(bars)


def test_historical_bar_writer_accepts_writer_implementation() -> None:
    writer: HistoricalBarWriter = StubHistoricalBarWriter()

    writer.write_bars([])

    assert writer.written_bars == []
