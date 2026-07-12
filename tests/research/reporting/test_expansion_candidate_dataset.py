from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.research.reporting.expansion_candidate_dataset import (
    ExpansionCandidateDataset,
)


def make_source() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                (
                    "session=asia"
                    "__weekday=Monday"
                    "__atr_regime=high_atr"
                    "__breakout_strength_bucket=Q4"
                ),
            ],
            "expanded_filter": [
                (
                    "{'session': 'asia', "
                    "'weekday': 'Monday', "
                    "'atr_regime': 'high_atr', "
                    "'breakout_strength_bucket': 'Q4'}"
                ),
            ],
            "base_candidate": [
                (
                    "session=asia"
                    "__weekday=Monday"
                    "__atr_regime=high_atr"
                ),
            ],
            "added_dimension": [
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q4",
            ],
        }
    )


def test_read_loads_csv_and_deserializes_expanded_filter(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )

    make_source().to_csv(
        input_path,
        index=False,
    )

    result = ExpansionCandidateDataset.read(
        input_path
    )

    assert result.loc[
        0,
        "expanded_filter",
    ] == {
        "session": "asia",
        "weekday": "Monday",
        "atr_regime": "high_atr",
        "breakout_strength_bucket": "Q4",
    }

    assert result.loc[
        0,
        "candidate",
    ] == (
        "session=asia"
        "__weekday=Monday"
        "__atr_regime=high_atr"
        "__breakout_strength_bucket=Q4"
    )


def test_read_rejects_missing_required_columns(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
        }
    ).to_csv(
        input_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match=(
            "Missing required expansion candidate columns: "
            r"\['expanded_filter'\]"
        ),
    ):
        ExpansionCandidateDataset.read(
            input_path
        )


def test_read_rejects_missing_file(
    tmp_path: Path,
) -> None:
    input_path = (
        tmp_path
        / "missing.csv"
    )

    with pytest.raises(
        FileNotFoundError,
        match="Expansion candidate file does not exist",
    ):
        ExpansionCandidateDataset.read(
            input_path
        )


def test_read_rejects_non_file_path(
    tmp_path: Path,
) -> None:
    with pytest.raises(
        ValueError,
        match="Expansion candidate path must be a file",
    ):
        ExpansionCandidateDataset.read(
            tmp_path
        )
