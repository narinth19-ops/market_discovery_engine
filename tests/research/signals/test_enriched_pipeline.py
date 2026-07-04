import pandas as pd

from src.research.signals.enriched_pipeline import EnrichedSignalPipeline


class FakeSignalPipeline:
    def run(self, data):
        return FakeObservationResult()


class FakeObservationResult:
    def to_frame(self):
        return pd.DataFrame(
            {
                "entry_time": pd.to_datetime(
                    [
                        "2024-01-01 01:00:00",
                        "2024-01-01 09:00:00",
                        "2024-01-01 14:00:00",
                    ]
                ),
                "atr": [1.0, 2.0, 3.0],
                "r_multiple": [1.0, -1.0, 0.5],
            }
        )


def test_enriched_signal_pipeline_adds_filter_columns():
    pipeline = EnrichedSignalPipeline(FakeSignalPipeline())

    result = pipeline.run(pd.DataFrame())

    assert "session" in result.columns
    assert "weekday" in result.columns
    assert "atr_regime" in result.columns
