import pandas as pd
import pytest

from src.research.candidate import CandidateFilter


def test_apply_single_filter():
    data = pd.DataFrame(
        {
            "session": ["Asia", "London", "Asia"],
            "value": [1, 2, 3],
        }
    )

    result = CandidateFilter().apply(data, {"session": "Asia"})

    assert len(result) == 2
    assert result["value"].tolist() == [1, 3]


def test_apply_multiple_filters():
    data = pd.DataFrame(
        {
            "session": ["Asia", "Asia", "London"],
            "weekday": ["Monday", "Tuesday", "Monday"],
            "value": [1, 2, 3],
        }
    )

    result = CandidateFilter().apply(
        data,
        {"session": "Asia", "weekday": "Monday"},
    )

    assert len(result) == 1
    assert result.iloc[0]["value"] == 1


def test_apply_empty_filters_returns_copy():
    data = pd.DataFrame({"value": [1, 2, 3]})

    result = CandidateFilter().apply(data, {})

    assert result.equals(data)
    assert result is not data


def test_apply_empty_dataframe_returns_copy():
    data = pd.DataFrame(columns=["session", "value"])

    result = CandidateFilter().apply(data, {"session": "Asia"})

    assert result.empty
    assert result is not data


def test_apply_missing_column_raises_key_error():
    data = pd.DataFrame({"session": ["Asia"]})

    with pytest.raises(KeyError):
        CandidateFilter().apply(data, {"weekday": "Monday"})
