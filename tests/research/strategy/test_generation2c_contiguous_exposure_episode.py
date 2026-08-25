from datetime import datetime
from decimal import Decimal

import pytest

from src.research.strategy.generation2c_portfolio_feasibility_evaluator import (
    ExposureMinuteResult,
    Generation2CExposureEpisode,
    build_generation2c_contiguous_exposure_episodes,
)


def _minute(
    *,
    active_trade_count: int,
    active_strategy_ids: tuple[str, ...],
    summed_position_multiplier: str,
    maximum_position_multiplier: str = "1",
) -> ExposureMinuteResult:
    return ExposureMinuteResult(
        active_trade_count=active_trade_count,
        active_strategy_count=len(active_strategy_ids),
        summed_position_multiplier=Decimal(
            summed_position_multiplier
        ),
        maximum_position_multiplier=Decimal(
            maximum_position_multiplier
        ),
        active_strategy_ids=active_strategy_ids,
    )


def test_empty_exposure_mapping_produces_empty_episode_tuple() -> None:
    result = build_generation2c_contiguous_exposure_episodes({})

    assert result == ()
    assert isinstance(result, tuple)


def test_isolated_exposure_minute_has_duration_one() -> None:
    timestamp = datetime(2020, 1, 2, 10, 0)

    result = build_generation2c_contiguous_exposure_episodes(
        {
            timestamp: _minute(
                active_trade_count=1,
                active_strategy_ids=("S01",),
                summed_position_multiplier="2.5",
                maximum_position_multiplier="2.5",
            ),
        }
    )

    assert result == (
        Generation2CExposureEpisode(
            start_timestamp=timestamp,
            end_timestamp=timestamp,
            duration_minutes=1,
            peak_active_trade_count=1,
            peak_active_strategy_count=1,
            peak_summed_position_multiplier=Decimal("2.5"),
            peak_simultaneous_full_atr_risk_fraction=Decimal(
                "0.001"
            ),
            participating_strategy_ids=("S01",),
        ),
    )


def test_exact_one_minute_adjacency_forms_one_episode() -> None:
    t0 = datetime(2020, 1, 2, 10, 0)
    t1 = datetime(2020, 1, 2, 10, 1)
    t2 = datetime(2020, 1, 2, 10, 2)

    result = build_generation2c_contiguous_exposure_episodes(
        {
            t0: _minute(
                active_trade_count=1,
                active_strategy_ids=("S01",),
                summed_position_multiplier="1",
            ),
            t1: _minute(
                active_trade_count=2,
                active_strategy_ids=("S01", "S02"),
                summed_position_multiplier="3",
            ),
            t2: _minute(
                active_trade_count=1,
                active_strategy_ids=("S02",),
                summed_position_multiplier="2",
            ),
        }
    )

    assert len(result) == 1

    episode = result[0]

    assert episode.start_timestamp == t0
    assert episode.end_timestamp == t2
    assert episode.duration_minutes == 3
    assert episode.participating_strategy_ids == (
        "S01",
        "S02",
    )


def test_gap_of_two_minutes_starts_new_episode() -> None:
    t0 = datetime(2020, 1, 2, 10, 0)
    t1 = datetime(2020, 1, 2, 10, 1)
    t3 = datetime(2020, 1, 2, 10, 3)

    result = build_generation2c_contiguous_exposure_episodes(
        {
            t0: _minute(
                active_trade_count=1,
                active_strategy_ids=("S01",),
                summed_position_multiplier="1",
            ),
            t1: _minute(
                active_trade_count=1,
                active_strategy_ids=("S01",),
                summed_position_multiplier="1",
            ),
            t3: _minute(
                active_trade_count=1,
                active_strategy_ids=("S02",),
                summed_position_multiplier="1",
            ),
        }
    )

    assert len(result) == 2

    assert result[0].start_timestamp == t0
    assert result[0].end_timestamp == t1
    assert result[0].duration_minutes == 2

    assert result[1].start_timestamp == t3
    assert result[1].end_timestamp == t3
    assert result[1].duration_minutes == 1


def test_episode_reports_exact_peak_metrics() -> None:
    t0 = datetime(2020, 1, 2, 10, 0)
    t1 = datetime(2020, 1, 2, 10, 1)
    t2 = datetime(2020, 1, 2, 10, 2)

    result = build_generation2c_contiguous_exposure_episodes(
        {
            t0: _minute(
                active_trade_count=2,
                active_strategy_ids=("S01", "S02"),
                summed_position_multiplier="4.5",
            ),
            t1: _minute(
                active_trade_count=5,
                active_strategy_ids=(
                    "S01",
                    "S02",
                    "S03",
                ),
                summed_position_multiplier="12.75",
            ),
            t2: _minute(
                active_trade_count=3,
                active_strategy_ids=("S02", "S03"),
                summed_position_multiplier="8.25",
            ),
        }
    )

    episode = result[0]

    assert episode.peak_active_trade_count == 5
    assert episode.peak_active_strategy_count == 3
    assert (
        episode.peak_summed_position_multiplier
        == Decimal("12.75")
    )
    assert (
        episode.peak_simultaneous_full_atr_risk_fraction
        == Decimal("0.005")
    )


def test_participating_strategy_ids_are_sorted_unique_union() -> None:
    t0 = datetime(2020, 1, 2, 10, 0)
    t1 = datetime(2020, 1, 2, 10, 1)
    t2 = datetime(2020, 1, 2, 10, 2)

    result = build_generation2c_contiguous_exposure_episodes(
        {
            t0: _minute(
                active_trade_count=2,
                active_strategy_ids=("S01", "S03"),
                summed_position_multiplier="2",
            ),
            t1: _minute(
                active_trade_count=2,
                active_strategy_ids=("S02", "S03"),
                summed_position_multiplier="2",
            ),
            t2: _minute(
                active_trade_count=1,
                active_strategy_ids=("S01",),
                summed_position_multiplier="1",
            ),
        }
    )

    assert result[0].participating_strategy_ids == (
        "S01",
        "S02",
        "S03",
    )


def test_episode_construction_is_mapping_order_independent() -> None:
    t0 = datetime(2020, 1, 2, 10, 0)
    t1 = datetime(2020, 1, 2, 10, 1)
    t4 = datetime(2020, 1, 2, 10, 4)

    rows = {
        t0: _minute(
            active_trade_count=1,
            active_strategy_ids=("S01",),
            summed_position_multiplier="1",
        ),
        t1: _minute(
            active_trade_count=2,
            active_strategy_ids=("S01", "S02"),
            summed_position_multiplier="3",
        ),
        t4: _minute(
            active_trade_count=1,
            active_strategy_ids=("S03",),
            summed_position_multiplier="4",
        ),
    }

    reversed_rows = dict(reversed(tuple(rows.items())))

    assert build_generation2c_contiguous_exposure_episodes(
        rows
    ) == build_generation2c_contiguous_exposure_episodes(
        reversed_rows
    )


def test_episode_rejects_missing_strategy_participation_identity() -> None:
    timestamp = datetime(2020, 1, 2, 10, 0)

    exposure = ExposureMinuteResult(
        active_trade_count=1,
        active_strategy_count=1,
        summed_position_multiplier=Decimal("1"),
        maximum_position_multiplier=Decimal("1"),
    )

    with pytest.raises(
        ValueError,
        match="strategy participation identity",
    ):
        build_generation2c_contiguous_exposure_episodes(
            {timestamp: exposure}
        )


def test_episode_rejects_non_datetime_key() -> None:
    with pytest.raises(
        TypeError,
        match="exposure timestamp must be datetime",
    ):
        build_generation2c_contiguous_exposure_episodes(
            {
                "2020-01-02T10:00:00": _minute(
                    active_trade_count=1,
                    active_strategy_ids=("S01",),
                    summed_position_multiplier="1",
                ),
            }
        )


def test_episode_rejects_non_exposure_minute_value() -> None:
    timestamp = datetime(2020, 1, 2, 10, 0)

    with pytest.raises(
        TypeError,
        match="exposure value must be ExposureMinuteResult",
    ):
        build_generation2c_contiguous_exposure_episodes(
            {timestamp: object()}
        )
