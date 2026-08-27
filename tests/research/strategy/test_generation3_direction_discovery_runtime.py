from __future__ import annotations

import pandas as pd
import pytest

from src.research.strategy.generation3_direction_discovery_runtime import (
    AnnualEvidenceEvaluator,
    EventMaterializer,
    ForwardReturnMaterializer,
)


def test_event_materializer_uses_exact_conjunction_and_session_canonicalization() -> None:
    frame = pd.DataFrame({
        "timestamp": pd.to_datetime(["2020-01-01 00:00", "2020-01-01 00:01", "2020-01-01 00:02"]),
        "session": ["asia", "asia", "london"],
        "breakout_strength_bucket": ["Q1", "Q2", "Q1"],
    })
    selected = EventMaterializer().materialize(
        frame, {"session": "Asia", "breakout_strength_bucket": "Q1"}
    )
    assert selected["timestamp"].tolist() == [pd.Timestamp("2020-01-01 00:00")]
    with pytest.raises(ValueError, match="missing predicate columns"):
        EventMaterializer().materialize(frame, {"unknown": "x"})


def test_forward_return_requires_exact_row_and_elapsed_endpoint() -> None:
    timestamps = pd.date_range("2020-01-01", periods=12, freq="min")
    prices = pd.DataFrame({"timestamp": timestamps, "close": range(100, 112)})
    result = ForwardReturnMaterializer(horizon=10).materialize(
        pd.Series([timestamps[0], timestamps[1]]), prices
    )
    assert result["failure_reason"].isna().all()
    assert result["forward_return"].tolist() == pytest.approx([0.1, 10 / 101])


def test_forward_return_fails_event_closed_on_gap_or_unavailable_endpoint() -> None:
    timestamps = list(pd.date_range("2020-01-01", periods=12, freq="min"))
    timestamps[10] = pd.Timestamp("2020-01-01 00:11")
    timestamps[11] = pd.Timestamp("2020-01-01 00:12")
    prices = pd.DataFrame({"timestamp": timestamps, "close": range(100, 112)})
    result = ForwardReturnMaterializer(horizon=10).materialize(
        pd.Series([timestamps[0], timestamps[2]]), prices
    )
    assert result["failure_reason"].tolist() == [
        "ROW_PLUS_10_TIMESTAMP_NOT_EVENT_PLUS_10_MINUTES",
        "ROW_PLUS_10_UNAVAILABLE",
    ]


def test_forward_return_rejects_duplicate_nonmonotonic_and_nonfinite_sources() -> None:
    base = pd.DataFrame({
        "timestamp": pd.date_range("2020-01-01", periods=11, freq="min"),
        "close": range(100, 111),
    })
    duplicate = base.copy()
    duplicate.loc[1, "timestamp"] = duplicate.loc[0, "timestamp"]
    with pytest.raises(ValueError, match="duplicate"):
        ForwardReturnMaterializer(10).materialize(pd.Series([], dtype="datetime64[ns]"), duplicate)
    nonfinite = base.copy()
    nonfinite.loc[1, "close"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        ForwardReturnMaterializer(10).materialize(pd.Series([], dtype="datetime64[ns]"), nonfinite)


def test_annual_evidence_requires_all_years_and_preserves_complete_bh_family() -> None:
    hypotheses = []
    for i in range(1, 12):
        values = {year: [0.01] for year in range(2016, 2026)}
        if i == 11:
            values[2020] = []
        hypotheses.append((f"G3_DESIGN_{i:02d}_V1", values))
    results = AnnualEvidenceEvaluator().evaluate(hypotheses)
    assert len(results) == 11
    assert results[0]["direction_disposition"] == "LONG"
    assert results[-1]["evaluable"] is False
    assert results[-1]["raw_p_value"] == 1.0
    assert results[-1]["adjusted_p_value"] == 1.0
    assert results[-1]["direction_disposition"] == "UNRESOLVED"
    assert results[-1]["exclusion_or_failure_reason"] == "INCOMPLETE_FOLD_EVIDENCE"
