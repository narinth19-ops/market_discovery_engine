from __future__ import annotations

from scripts.run_candidate_discovery import build_pipeline

from src.research.signal_filters.atr_regime_signal_filter import (
    ATRRegimeSignalFilter,
)
from src.research.signal_filters.filter_value import (
    FilterValue,
)


def test_build_pipeline_creates_signal_filter_from_builtin_registry() -> None:
    pipeline = build_pipeline(
        signal_filter_config={
            "name": "atr_regime",
            "params": {
                "filter_value": FilterValue(
                    dimension="atr_regime",
                    value="high",
                ),
            },
        }
    )

    assert isinstance(
        pipeline.pipeline.signal_filter,
        ATRRegimeSignalFilter,
    )
