from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_candidate_expansion_walk_forward as runner


class SpyWalkForwardExpansionAdapter:
    instances: list["SpyWalkForwardExpansionAdapter"] = []

    def __init__(self) -> None:
        self.candidates: pd.DataFrame | None = None
        self.observations_by_year: object | None = None

        self.__class__.instances.append(self)

    def run(
        self,
        candidates: pd.DataFrame,
        observations_by_year,
    ) -> pd.DataFrame:
        self.candidates = candidates
        self.observations_by_year = observations_by_year

        return pd.DataFrame(
            {
                "candidate": [
                    "session=asia",
                ],
                "test_year": [
                    2021,
                ],
                "mean_r": [
                    0.25,
                ],
                "count": [
                    120,
                ],
            }
        )


def make_source() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
            "expanded_filter": [
                "{'session': 'asia'}",
            ],
        }
    )


def make_observations_by_year() -> dict[int, pd.DataFrame]:
    return {
        2020: pd.DataFrame(
            {
                "timestamp": [
                    "2020-01-06 01:00:00",
                ],
                "outcome_value": [
                    0.50,
                ],
                "outcome_metadata": [
                    {
                        "atr": 10.0,
                    }
                ],
            }
        )
    }


def expected_result() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "candidate": [
                "session=asia",
            ],
            "test_year": [
                2021,
            ],
            "mean_r": [
                0.25,
            ],
            "count": [
                120,
            ],
        }
    )


def test_run_reads_expansions_runs_adapter_and_writes_output(
    tmp_path: Path,
    monkeypatch,
) -> None:
    SpyWalkForwardExpansionAdapter.instances.clear()

    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )
    output_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    source = make_source()

    source.to_csv(
        input_path,
        index=False,
    )

    observations_by_year = make_observations_by_year()

    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        SpyWalkForwardExpansionAdapter,
    )

    result = runner.run(
        input_path=input_path,
        output_path=output_path,
        observations_by_year=observations_by_year,
    )

    assert len(
        SpyWalkForwardExpansionAdapter.instances
    ) == 1

    adapter = (
        SpyWalkForwardExpansionAdapter.instances[0]
    )

    assert adapter.candidates is not None

    assert adapter.candidates.loc[
        0,
        "candidate",
    ] == "session=asia"

    assert adapter.candidates.loc[
        0,
        "expanded_filter",
    ] == {
        "session": "asia",
    }

    assert (
        adapter.observations_by_year
        is observations_by_year
    )

    expected = expected_result()

    pd.testing.assert_frame_equal(
        result,
        expected,
    )

    assert output_path.exists()

    written = pd.read_csv(
        output_path
    )

    pd.testing.assert_frame_equal(
        written,
        expected,
    )


def test_main_runs_with_default_paths(
    monkeypatch,
) -> None:
    received: dict[str, object] = {}

    def fake_run(
        *,
        input_path: str | Path = (
            runner.DEFAULT_INPUT_PATH
        ),
        output_path: str | Path = (
            runner.DEFAULT_OUTPUT_PATH
        ),
        observations_by_year=None,
    ) -> pd.DataFrame:
        received["input_path"] = input_path
        received["output_path"] = output_path
        received["observations_by_year"] = (
            observations_by_year
        )

        return pd.DataFrame()

    monkeypatch.setattr(
        runner,
        "run",
        fake_run,
    )

    runner.main()

    assert (
        received["input_path"]
        == runner.DEFAULT_INPUT_PATH
    )
    assert (
        received["output_path"]
        == runner.DEFAULT_OUTPUT_PATH
    )
    assert received["observations_by_year"] is None


def test_run_uses_production_observation_stream_factory(
    tmp_path: Path,
    monkeypatch,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )
    output_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    make_source().to_csv(
        input_path,
        index=False,
    )

    streamed_years = [
        (
            2020,
            pd.DataFrame(
                {
                    "timestamp": [
                        "2020-01-06 01:00:00",
                    ],
                    "outcome_value": [
                        0.5,
                    ],
                    "atr": [
                        10.0,
                    ],
                    "session": [
                        "asia",
                    ],
                    "weekday": [
                        "Monday",
                    ],
                    "atr_regime": [
                        "mid_atr",
                    ],
                    "breakout_strength_bucket": [
                        "Q2",
                    ],
                    "pdh_distance_bucket": [
                        "above",
                    ],
                    "pdl_distance_bucket": [
                        "above",
                    ],
                }
            ),
        ),
    ]

    class SpyRepository:
        instances: list["SpyRepository"] = []

        def __init__(
            self,
            cache_dir: Path,
            columns: tuple[str, ...] | None = None,
        ) -> None:
            self.cache_dir = cache_dir
            self.columns = columns
            self.iter_calls = 0

            self.__class__.instances.append(self)

        def iter_years(self):
            self.iter_calls += 1
            yield from streamed_years

    class StreamingSpyAdapter:
        received_source = None
        received_years = None

        def run(
            self,
            candidates: pd.DataFrame,
            observations_by_year,
        ) -> pd.DataFrame:
            self.__class__.received_source = (
                observations_by_year
            )

            assert callable(
                observations_by_year
            )

            self.__class__.received_years = list(
                observations_by_year()
            )

            return expected_result()

    projected_columns = (
        "projected_column",
    )

    monkeypatch.setattr(
        runner,
        "EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS",
        projected_columns,
    )

    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        SpyRepository,
    )
    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        StreamingSpyAdapter,
    )

    result = runner.run(
        input_path=input_path,
        output_path=output_path,
    )

    assert len(
        SpyRepository.instances
    ) == 1

    repository = SpyRepository.instances[0]

    assert repository.cache_dir == runner.CACHE_DIR
    assert repository.columns is projected_columns
    assert repository.iter_calls == 1

    assert callable(
        StreamingSpyAdapter.received_source
    )

    assert (
        StreamingSpyAdapter.received_years[0][0]
        == 2020
    )

    pd.testing.assert_frame_equal(
        result,
        expected_result(),
    )

    assert output_path.exists()


def test_run_deserializes_expanded_filter_before_adapter(
    tmp_path: Path,
    monkeypatch,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )
    output_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    pd.DataFrame(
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
        }
    ).to_csv(
        input_path,
        index=False,
    )

    received: dict[str, object] = {}

    class ExpandedFilterSpyAdapter:
        def run(
            self,
            candidates: pd.DataFrame,
            observations_by_year,
        ) -> pd.DataFrame:
            received["expanded_filter"] = (
                candidates.loc[
                    0,
                    "expanded_filter",
                ]
            )

            return expected_result()

    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        ExpandedFilterSpyAdapter,
    )

    runner.run(
        input_path=input_path,
        output_path=output_path,
        observations_by_year=make_observations_by_year(),
    )

    assert received["expanded_filter"] == {
        "session": "asia",
        "weekday": "Monday",
        "atr_regime": "high_atr",
        "breakout_strength_bucket": "Q4",
    }


def test_expansion_observation_projection_excludes_runtime_regime_columns(
) -> None:
    from src.research.observations.schema import (
        EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS,
    )

    columns = set(
        EXPANSION_WALK_FORWARD_OBSERVATION_COLUMNS
    )

    assert {
        "atr",
        "range_compression_ratio_20",
        "parkinson_volatility_20",
    }.issubset(columns)

    assert {
        "atr_regime",
        "range_compression_regime",
        "parkinson_volatility_regime",
    }.isdisjoint(columns)


def test_run_includes_base_candidates_for_incremental_analysis(
    tmp_path: Path,
    monkeypatch,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )
    output_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    pd.DataFrame(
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
        }
    ).to_csv(
        input_path,
        index=False,
    )

    received = {}

    class CandidateSpyAdapter:
        def run(
            self,
            candidates: pd.DataFrame,
            observations_by_year,
        ) -> pd.DataFrame:
            received["candidates"] = candidates.copy()

            return expected_result()

    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        CandidateSpyAdapter,
    )

    runner.run(
        input_path=input_path,
        output_path=output_path,
        observations_by_year=make_observations_by_year(),
    )

    candidates = received["candidates"]

    assert len(candidates) == 2

    assert (
        "session=asia"
        "__weekday=Monday"
        "__atr_regime=high_atr"
        "__breakout_strength_bucket=Q4"
    ) in candidates["candidate"].tolist()

    assert (
        "session=asia"
        "__weekday=Monday"
        "__atr_regime=high_atr"
    ) in candidates["candidate"].tolist()


def test_run_applies_refinement_frontier_filter(
    tmp_path: Path,
    monkeypatch,
) -> None:
    input_path = (
        tmp_path
        / "candidate_expansion.csv"
    )
    frontier_path = (
        tmp_path
        / "refinement_expansion_frontier.csv"
    )
    output_path = (
        tmp_path
        / "candidate_expansion_walk_forward.csv"
    )

    pd.DataFrame(
        {
            "candidate": [
                "breakout_strength_bucket=Q3__parkinson_volatility_regime=high",
                "breakout_strength_bucket=Q3__parkinson_volatility_regime=low",
            ],
            "expanded_filter": [
                "{'breakout_strength_bucket': 'Q3', 'parkinson_volatility_regime': 'high'}",
                "{'breakout_strength_bucket': 'Q3', 'parkinson_volatility_regime': 'low'}",
            ],
            "base_candidate": [
                "parkinson_volatility_regime=high",
                "parkinson_volatility_regime=low",
            ],
            "added_dimension": [
                "breakout_strength_bucket",
                "breakout_strength_bucket",
            ],
            "added_value": [
                "Q3",
                "Q3",
            ],
        }
    ).to_csv(
        input_path,
        index=False,
    )

    pd.DataFrame(
        {
            "root_property": [
                "parkinson_volatility_regime",
            ],
            "root_value": [
                "high",
            ],
            "child_property": [
                "breakout_strength_bucket",
            ],
            "child_value": [
                "Q3",
            ],
        }
    ).to_csv(
        frontier_path,
        index=False,
    )

    received = {}

    class CandidateSpyAdapter:
        def run(
            self,
            candidates: pd.DataFrame,
            observations_by_year,
        ) -> pd.DataFrame:
            received["candidates"] = candidates.copy()

            return expected_result()

    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        CandidateSpyAdapter,
    )

    runner.run(
        input_path=input_path,
        frontier_path=frontier_path,
        output_path=output_path,
        observations_by_year=make_observations_by_year(),
    )

    candidates = received["candidates"]

    assert len(candidates) == 1

    assert (
        candidates.iloc[0]["candidate"]
        == "breakout_strength_bucket=Q3__parkinson_volatility_regime=high"
    )
