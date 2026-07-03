from __future__ import annotations

import pandas as pd
import pytest

from src.research.signal_filters.session_filter_research import (
    add_session_column,
    assign_session,
    summarize_by_session,
)


def test_assign_session_asia():
    ts = pd.Timestamp("2015-01-01 03:00:00")
    assert assign_session(ts) == "asia"


def test_assign_session_london():
    ts = pd.Timestamp("2015-01-01 10:00:00")
    assert assign_session(ts) == "london"


def test_assign_session_new_york():
    ts = pd.Timestamp("2015-01-01 15:00:00")
    assert assign_session(ts) == "new_york"


def test_assign_session_other():
    ts = pd.Timestamp("2015-01-01 23:00:00")
    assert assign_session(ts) == "other"


def test_add_session_column():
    observations = pd.DataFrame(
        {
            "entry_time": [
                "2015-01-01 03:00:00",
                "2015-01-01 10:00:00",
                "2015-01-01 15:00:00",
            ],
            "r": [1.0, -1.0, 0.5],
        }
    )

    result = add_session_column(observations)

    assert list(result["session"]) == ["asia", "london", "new_york"]


def test_add_session_column_raises_for_missing_timestamp():
    observations = pd.DataFrame({"r": [1.0]})

    with pytest.raises(ValueError, match="Missing timestamp column"):
        add_session_column(observations)


def test_summarize_by_session():
    observations = pd.DataFrame(
        {
            "session": ["asia", "asia", "london", "london"],
            "r": [1.0, -0.5, 2.0, -1.0],
        }
    )

    result = summarize_by_session(observations)

    assert set(result["session"]) == {"asia", "london"}
    assert set(result["count"]) == {2}
    assert "profit_factor" in result.columns
    assert "mean_r" in result.columns


def test_summarize_by_session_raises_for_missing_r():
    observations = pd.DataFrame({"session": ["asia"]})

    with pytest.raises(ValueError, match="Missing R column"):
        summarize_by_session(observations)
