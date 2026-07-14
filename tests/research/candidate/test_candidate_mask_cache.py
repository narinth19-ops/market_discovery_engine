from __future__ import annotations

import pandas as pd

from src.research.candidate.mask_cache import (
    CandidateMaskCache,
)


def test_get_reuses_cached_mask_for_same_filter(
    monkeypatch,
) -> None:
    data = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
        }
    )

    comparison_calls = 0
    original_eq = pd.Series.__eq__

    def counting_eq(self, other):
        nonlocal comparison_calls
        comparison_calls += 1
        return original_eq(self, other)

    monkeypatch.setattr(
        pd.Series,
        "__eq__",
        counting_eq,
    )

    cache = CandidateMaskCache(data)

    first = cache.get(
        column="session",
        value="Asia",
    )

    second = cache.get(
        column="session",
        value="Asia",
    )

    expected = pd.Series(
        [True, False, True],
        index=data.index,
        name="session",
    )

    pd.testing.assert_series_equal(
        first,
        expected,
    )

    assert second is first
    assert comparison_calls == 1


def test_apply_combines_cached_masks_for_multiple_filters(
    monkeypatch,
) -> None:
    data = pd.DataFrame(
        {
            "session": [
                "Asia",
                "Asia",
                "London",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Monday",
            ],
            "value": [
                1,
                2,
                3,
            ],
        },
        index=[
            10,
            20,
            30,
        ],
    )

    comparison_calls = 0
    original_eq = pd.Series.__eq__

    def counting_eq(self, other):
        nonlocal comparison_calls
        comparison_calls += 1
        return original_eq(self, other)

    monkeypatch.setattr(
        pd.Series,
        "__eq__",
        counting_eq,
    )

    cache = CandidateMaskCache(data)

    first = cache.apply(
        {
            "session": "Asia",
            "weekday": "Monday",
        }
    )

    second = cache.apply(
        {
            "session": "Asia",
            "weekday": "Monday",
        }
    )

    expected = data.loc[[10]].copy()

    pd.testing.assert_frame_equal(
        first,
        expected,
    )

    pd.testing.assert_frame_equal(
        second,
        expected,
    )

    assert comparison_calls == 2


def test_apply_empty_filters_returns_copy() -> None:
    data = pd.DataFrame(
        {
            "value": [1, 2, 3],
        }
    )

    result = CandidateMaskCache(data).apply({})

    assert result.equals(data)
    assert result is not data


def test_apply_missing_column_raises_key_error() -> None:
    data = pd.DataFrame(
        {
            "session": ["Asia"],
        }
    )

    cache = CandidateMaskCache(data)

    try:
        cache.apply(
            {
                "weekday": "Monday",
            }
        )
    except KeyError as exc:
        assert str(exc) == (
            "'Missing required filter column: weekday'"
        )
    else:
        raise AssertionError(
            "Expected KeyError for missing filter column"
        )


def test_apply_reuses_individual_masks_across_candidates(
    monkeypatch,
) -> None:
    data = pd.DataFrame(
        {
            "session": [
                "Asia",
                "Asia",
                "London",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Monday",
            ],
            "atr_regime": [
                "high",
                "low",
                "high",
            ],
        }
    )

    comparison_calls: list[tuple[str | None, object]] = []
    original_eq = pd.Series.__eq__

    def counting_eq(self, other):
        comparison_calls.append(
            (
                self.name,
                other,
            )
        )
        return original_eq(self, other)

    monkeypatch.setattr(
        pd.Series,
        "__eq__",
        counting_eq,
    )

    cache = CandidateMaskCache(data)

    cache.apply(
        {
            "session": "Asia",
            "weekday": "Monday",
        }
    )

    cache.apply(
        {
            "session": "Asia",
            "atr_regime": "high",
        }
    )

    assert comparison_calls.count(
        (
            "session",
            "Asia",
        )
    ) == 1

    assert comparison_calls.count(
        (
            "weekday",
            "Monday",
        )
    ) == 1

    assert comparison_calls.count(
        (
            "atr_regime",
            "high",
        )
    ) == 1


