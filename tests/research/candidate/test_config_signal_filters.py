from __future__ import annotations

from pathlib import Path

from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)


def test_load_reads_signal_filters(
    tmp_path: Path,
) -> None:

    config_file = tmp_path / "config.yaml"

    config_file.write_text(
        """
candidate_discovery:
  dimensions:
    session:
      - Asia

  signal_filters:
    - name: atr_regime
      params:
        dimension: atr_regime
        value: high
"""
    )

    config = CandidateDiscoveryConfigLoader().load(
        config_file
    )

    assert config.signal_filters == [
        {
            "name": "atr_regime",
            "params": {
                "dimension": "atr_regime",
                "value": "high",
            },
        }
    ]
