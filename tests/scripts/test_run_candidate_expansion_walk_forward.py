from __future__ import annotations

from pathlib import Path

import pandas as pd

import scripts.run_candidate_expansion_walk_forward as runner


class SpyWalkForwardExpansionAdapter:
    instances: list["SpyWalkForwardExpansionAdapter"] = []

    def __init__(self) -> None:
        self.candidates: pd.DataFrame | None = None
        self.observations_by_year: dict[int, pd.DataFrame] | None = None

        self.__class__.instances.append(self)

    def run(
        self,
        candidates: pd.DataFrame,
        observations_by_year: dict[int, pd.DataFrame],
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

    pd.testing.assert_frame_equal(
        adapter.candidates,
        source,
    )

    assert (
        adapter.observations_by_year
        is observations_by_year
    )

    expected = pd.DataFrame(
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


def test_run_loads_production_observations_when_not_provided(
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

    make_source().to_csv(
        input_path,
        index=False,
    )

    observations_by_year = make_observations_by_year()
    loader_calls = 0

    def fake_load_observation_cache() -> dict[int, pd.DataFrame]:
        nonlocal loader_calls
        loader_calls += 1
        return observations_by_year

    monkeypatch.setattr(
        runner,
        "WalkForwardExpansionAdapter",
        SpyWalkForwardExpansionAdapter,
    )
    monkeypatch.setattr(
        runner,
        "load_observation_cache",
        fake_load_observation_cache,
        raising=False,
    )

    runner.run(
        input_path=input_path,
        output_path=output_path,
    )

    assert loader_calls == 1

    adapter = (
        SpyWalkForwardExpansionAdapter.instances[0]
    )

    assert (
        adapter.observations_by_year
        is observations_by_year
    )


def test_main_runs_with_default_paths(
    monkeypatch,
) -> None:
    received: dict[str, object] = {}

    def fake_run(
        *,
        input_path: str | Path = runner.DEFAULT_INPUT_PATH,
        output_path: str | Path = runner.DEFAULT_OUTPUT_PATH,
        observations_by_year: dict[int, pd.DataFrame] | None = None,
    ) -> pd.DataFrame:
        received["input_path"] = input_path
        received["output_path"] = output_path
        received["observations_by_year"] = observations_by_year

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
