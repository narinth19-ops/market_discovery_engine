from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.research.observations.yearly_cache_builder import YearlyObservationCacheBuilder


class FakePipeline:
    def __init__(self, frame: pd.DataFrame):
        self.frame = frame
        self.called = False

    def run(self, feature_frame: pd.DataFrame):
        self.called = True
        return FakeDataset(self.frame)


class FakeDataset:
    def __init__(self, frame: pd.DataFrame):
        self.frame = frame

    def to_frame(self) -> pd.DataFrame:
        return self.frame


def test_yearly_observation_cache_builder_builds_cache_for_csv(tmp_path):
    csv_path = Path("data/unzipped/xauusd_2024/DAT_ASCII_XAUUSD_M1_2024.csv")
    cache_dir = tmp_path / "cache"

    market_frame = pd.DataFrame(
        [
            {
                "close": 2000.0,
                "high": 2001.0,
                "low": 1999.0,
            }
        ]
    )

    observation_frame = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 1.0,
                "horizon": 10,
                "session": "London",
            }
        ]
    )

    pipeline = FakePipeline(observation_frame)

    builder = YearlyObservationCacheBuilder(
        cache_dir=cache_dir,
        market_data_loader=lambda path: market_frame,
        pipeline_factory=lambda: pipeline,
    )

    result = builder.build_for_csv(csv_path)

    expected_cache_path = cache_dir / "observations_2024.parquet"

    assert pipeline.called
    assert expected_cache_path.exists()

    loaded = pd.read_parquet(expected_cache_path)

    pd.testing.assert_frame_equal(result, observation_frame)
    pd.testing.assert_frame_equal(loaded, observation_frame)


def test_yearly_observation_cache_builder_extracts_year_from_csv_path(tmp_path):
    builder = YearlyObservationCacheBuilder(
        cache_dir=tmp_path,
        market_data_loader=lambda path: pd.DataFrame(),
        pipeline_factory=lambda: FakePipeline(pd.DataFrame()),
    )

    csv_path = Path("DAT_ASCII_XAUUSD_M1_2021.csv")

    assert builder.extract_year(csv_path) == 2021


def test_yearly_observation_cache_builder_persists_liquidity_columns(
    tmp_path,
) -> None:
    csv_path = Path(
        "data/unzipped/xauusd_2024/"
        "DAT_ASCII_XAUUSD_M1_2024.csv"
    )
    cache_dir = tmp_path / "cache"

    market_frame = pd.DataFrame(
        [
            {
                "close": 2000.0,
                "high": 2001.0,
                "low": 1999.0,
            }
        ]
    )

    observation_frame = pd.DataFrame(
        [
            {
                "timestamp": pd.Timestamp("2024-01-01"),
                "signal_name": "breakout",
                "direction": "long",
                "outcome_value": 1.0,
                "horizon": 10,
                "previous_day_high_rejection": True,
                "previous_day_low_rejection": False,
                "previous_day_high_sweep_distance": 1.25,
                "previous_day_low_sweep_distance": 0.0,
                "previous_day_high_recovery_distance": 0.75,
                "previous_day_low_recovery_distance": 0.0,
            }
        ]
    )

    pipeline = FakePipeline(observation_frame)

    builder = YearlyObservationCacheBuilder(
        cache_dir=cache_dir,
        market_data_loader=lambda path: market_frame,
        pipeline_factory=lambda: pipeline,
    )

    result = builder.build_for_csv(csv_path)

    expected_cache_path = (
        cache_dir / "observations_2024.parquet"
    )

    loaded = pd.read_parquet(expected_cache_path)

    liquidity_columns = [
        "previous_day_high_rejection",
        "previous_day_low_rejection",
        "previous_day_high_sweep_distance",
        "previous_day_low_sweep_distance",
        "previous_day_high_recovery_distance",
        "previous_day_low_recovery_distance",
    ]

    assert pipeline.called
    assert expected_cache_path.exists()

    pd.testing.assert_frame_equal(
        result[liquidity_columns],
        observation_frame[liquidity_columns],
    )
    pd.testing.assert_frame_equal(
        loaded[liquidity_columns],
        observation_frame[liquidity_columns],
    )
