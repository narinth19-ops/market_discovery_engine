from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.research.candidate.candidate_prefix_mask_state import (
    CandidatePrefixMaskState,
)


@dataclass
class CountingMask:
    values: tuple[bool, ...]
    combine_counter: list[int]

    def __and__(
        self,
        other: "CountingMask",
    ) -> "CountingMask":
        self.combine_counter[0] += 1

        return CountingMask(
            values=tuple(
                left and right
                for left, right in zip(
                    self.values,
                    other.values,
                    strict=True,
                )
            ),
            combine_counter=self.combine_counter,
        )


class StubAtomicMaskIndex:
    def __init__(
        self,
        masks: dict[
            tuple[str, object],
            CountingMask,
        ],
    ) -> None:
        self._masks = masks

    def get(
        self,
        observations: pd.DataFrame,
        column: str,
        value: object,
    ) -> CountingMask:
        return self._masks[(column, value)]


def test_reuses_common_prefix_from_previous_candidate() -> None:
    observations = pd.DataFrame(
        index=range(4),
    )
    combine_counter = [0]

    atomic_mask_index = StubAtomicMaskIndex(
        {
            (
                "session",
                "Asia",
            ): CountingMask(
                (
                    True,
                    True,
                    False,
                    True,
                ),
                combine_counter,
            ),
            (
                "atr_regime",
                "high",
            ): CountingMask(
                (
                    True,
                    False,
                    True,
                    True,
                ),
                combine_counter,
            ),
            (
                "weekday",
                "Monday",
            ): CountingMask(
                (
                    True,
                    False,
                    False,
                    True,
                ),
                combine_counter,
            ),
            (
                "weekday",
                "Tuesday",
            ): CountingMask(
                (
                    False,
                    True,
                    True,
                    False,
                ),
                combine_counter,
            ),
        }
    )
    state = CandidatePrefixMaskState()

    monday = state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
            (
                "weekday",
                "Monday",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )
    tuesday = state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
            (
                "weekday",
                "Tuesday",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    assert monday.values == (
        True,
        False,
        False,
        True,
    )
    assert tuesday.values == (
        False,
        False,
        False,
        False,
    )

    assert combine_counter == [3]


def test_does_not_retain_observation_dataframe() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
        }
    )

    class AtomicMaskIndex:
        def get(
            self,
            observations: pd.DataFrame,
            column: str,
            value: object,
        ) -> pd.Series:
            return observations[column].eq(value)

    state = CandidatePrefixMaskState()

    state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
        ),
        atomic_mask_index=AtomicMaskIndex(),
    )

    assert all(
        value is not observations
        for value in vars(state).values()
    )


def test_replaces_prefix_masks_with_latest_candidate_only() -> None:
    observations = pd.DataFrame(
        {
            "session": [
                "Asia",
                "London",
                "Asia",
            ],
            "atr_regime": [
                "high",
                "high",
                "low",
            ],
            "weekday": [
                "Monday",
                "Tuesday",
                "Wednesday",
            ],
        }
    )

    class AtomicMaskIndex:
        def get(
            self,
            observations: pd.DataFrame,
            column: str,
            value: object,
        ) -> pd.Series:
            return observations[column].eq(value)

    state = CandidatePrefixMaskState()
    atomic_mask_index = AtomicMaskIndex()

    state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
            (
                "weekday",
                "Monday",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    state.get(
        observations=observations,
        filters=(
            (
                "session",
                "London",
            ),
            (
                "atr_regime",
                "high",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    assert state._previous_filters == (
        (
            "session",
            "London",
        ),
        (
            "atr_regime",
            "high",
        ),
    )
    assert len(state._prefix_masks) == 2


def test_reuses_prefix_when_next_candidate_is_shorter() -> None:
    observations = pd.DataFrame(
        index=range(4),
    )
    combine_counter = [0]

    atomic_mask_index = StubAtomicMaskIndex(
        {
            (
                "session",
                "Asia",
            ): CountingMask(
                (
                    True,
                    True,
                    False,
                    True,
                ),
                combine_counter,
            ),
            (
                "atr_regime",
                "high",
            ): CountingMask(
                (
                    True,
                    False,
                    True,
                    True,
                ),
                combine_counter,
            ),
            (
                "weekday",
                "Monday",
            ): CountingMask(
                (
                    True,
                    False,
                    False,
                    True,
                ),
                combine_counter,
            ),
        }
    )
    state = CandidatePrefixMaskState()

    state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
            (
                "weekday",
                "Monday",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    result = state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    assert result.values == (
        True,
        False,
        False,
        True,
    )
    assert combine_counter == [2]
    assert len(state._prefix_masks) == 2


def test_restarts_when_next_candidate_has_no_common_prefix() -> None:
    observations = pd.DataFrame(
        index=range(4),
    )
    combine_counter = [0]

    atomic_mask_index = StubAtomicMaskIndex(
        {
            (
                "session",
                "Asia",
            ): CountingMask(
                (
                    True,
                    True,
                    False,
                    True,
                ),
                combine_counter,
            ),
            (
                "atr_regime",
                "high",
            ): CountingMask(
                (
                    True,
                    False,
                    True,
                    True,
                ),
                combine_counter,
            ),
            (
                "weekday",
                "Monday",
            ): CountingMask(
                (
                    True,
                    False,
                    False,
                    True,
                ),
                combine_counter,
            ),
            (
                "session",
                "London",
            ): CountingMask(
                (
                    False,
                    True,
                    False,
                    False,
                ),
                combine_counter,
            ),
            (
                "atr_regime",
                "low",
            ): CountingMask(
                (
                    True,
                    True,
                    False,
                    False,
                ),
                combine_counter,
            ),
        }
    )
    state = CandidatePrefixMaskState()

    state.get(
        observations=observations,
        filters=(
            (
                "session",
                "Asia",
            ),
            (
                "atr_regime",
                "high",
            ),
            (
                "weekday",
                "Monday",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    result = state.get(
        observations=observations,
        filters=(
            (
                "session",
                "London",
            ),
            (
                "atr_regime",
                "low",
            ),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    assert result.values == (
        False,
        True,
        False,
        False,
    )
    assert combine_counter == [3]
    assert state._previous_filters == (
        (
            "session",
            "London",
        ),
        (
            "atr_regime",
            "low",
        ),
    )
    assert len(state._prefix_masks) == 2


def test_stops_atomic_lookup_after_mask_becomes_empty() -> None:
    observations = pd.DataFrame(
        index=range(3),
    )

    class CountingAtomicMaskIndex:
        def __init__(self) -> None:
            self.calls: list[tuple[str, object]] = []

        def get(
            self,
            observations: pd.DataFrame,
            column: str,
            value: object,
        ) -> pd.Series:
            self.calls.append((column, value))

            if len(self.calls) == 1:
                return pd.Series(
                    [False, False, False],
                    index=observations.index,
                )

            return pd.Series(
                [True, True, True],
                index=observations.index,
            )

    atomic_mask_index = CountingAtomicMaskIndex()
    state = CandidatePrefixMaskState()

    result = state.get(
        observations=observations,
        filters=(
            ("session", "Asia"),
            ("atr_regime", "high"),
            ("weekday", "Monday"),
        ),
        atomic_mask_index=atomic_mask_index,
    )

    pd.testing.assert_series_equal(
        result,
        pd.Series(
            [False, False, False],
            index=observations.index,
        ),
    )

    assert atomic_mask_index.calls == [
        ("session", "Asia"),
    ]

    assert state._previous_filters == (
        ("session", "Asia"),
        ("atr_regime", "high"),
        ("weekday", "Monday"),
    )

    assert len(state._prefix_masks) == 3
