from __future__ import annotations

from src.research.candidate.config import (
    CandidateDiscoveryConfig,
)
from scripts.run_candidate_discovery import (
    build_pipeline,
)


def test_build_pipeline_accepts_signal_filter_config() -> None:
    pipeline = build_pipeline(
        signal_filter_config=[
            {
                "name": "atr_regime",
                "params": {
                    "dimension": "atr_regime",
                    "value": "high",
                },
            }
        ]
    )

    assert pipeline is not None
