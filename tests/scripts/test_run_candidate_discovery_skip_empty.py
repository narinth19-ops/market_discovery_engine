from __future__ import annotations

from unittest.mock import Mock

import pandas as pd

from scripts.run_candidate_discovery import (
    process_candidate_year,
)


def test_process_candidate_year_records_empty_observations() -> None:
    engine = Mock()
    observations = pd.DataFrame(
        columns=[
            "timestamp",
            "outcome_value",
        ]
    )

    process_candidate_year(
        engine=engine,
        year=2025,
        observations=observations,
    )

    engine.process_year.assert_called_once_with(
        year=2025,
        observations=observations,
    )


def test_process_candidate_year_processes_non_empty_observations() -> None:
    engine = Mock()
    observations = pd.DataFrame(
        {
            "timestamp": [
                pd.Timestamp("2025-01-02 08:00:00"),
            ],
            "outcome_value": [
                1.0,
            ],
        }
    )

    process_candidate_year(
        engine=engine,
        year=2025,
        observations=observations,
    )

    engine.process_year.assert_called_once_with(
        year=2025,
        observations=observations,
    )


def test_process_candidate_year_passes_candidate_filter() -> None:
    engine = Mock()

    observations = pd.DataFrame(
        {
            "timestamp": [
                pd.Timestamp("2025-01-02 08:00:00"),
            ],
            "outcome_value": [
                1.0,
            ],
        }
    )

    candidate_filter = {
        "atr_regime": "high",
    }

    process_candidate_year(
        engine=engine,
        year=2025,
        observations=observations,
        candidate_filter=candidate_filter,
    )

    engine.process_year.assert_called_once_with(
        year=2025,
        observations=observations,
        candidate_filter=candidate_filter,
    )
