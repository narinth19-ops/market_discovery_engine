import pandas as pd

from src.research.signals.enriched_pipeline import EnrichedSignalPipeline


class FakeSignalPipeline:
    def run(self, data):
        return FakeObservationResult()


class FakeObservationResult:
    def to_frame(self):
        return pd.DataFrame(
            {
                "timestamp": pd.to_datetime(
                    [
                        "2024-01-01 01:00:00",
                        "2024-01-01 09:00:00",
                        "2024-01-01 14:00:00",
                    ]
                ),
                "signal_name": ["breakout", "breakout", "breakout"],
                "direction": [1, -1, 1],
                "outcome_value": [1.0, -1.0, 0.5],
                "horizon": [12, 12, 12],
                "event_metadata": [
                    {
                        "session": "asia",
                        "weekday": "monday",
                        "atr": 1.0,
                        "atr_regime": "low",
                    },
                    {
                        "session": "london",
                        "weekday": "monday",
                        "atr": 2.0,
                        "atr_regime": "medium",
                    },
                    {
                        "session": "new_york",
                        "weekday": "monday",
                        "atr": 3.0,
                        "atr_regime": "high",
                    },
                ],
                "outcome_metadata": [{}, {}, {}],
            }
        )


def test_enriched_signal_pipeline_adds_filter_columns():
    pipeline = EnrichedSignalPipeline(FakeSignalPipeline())

    result = pipeline.run(pd.DataFrame())

    assert "session" in result.columns
    assert "weekday" in result.columns
    assert "atr_regime" in result.columns
    assert "atr" in result.columns
