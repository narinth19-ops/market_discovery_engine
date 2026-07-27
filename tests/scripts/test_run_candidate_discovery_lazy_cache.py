from __future__ import annotations

from pathlib import Path

import pandas as pd

from scripts import run_candidate_discovery as runner


class FakeObservationCacheRepository:
    received_cache_dir: Path | None = None
    load_all_called = False

    def __init__(
        self,
        cache_dir: Path,
    ) -> None:
        self.__class__.received_cache_dir = cache_dir

    def iter_years(self):
        yield (
            2023,
            pd.DataFrame({"value": [1]}),
        )
        yield (
            2024,
            pd.DataFrame({"value": [2]}),
        )

    def load_all(self):
        self.__class__.load_all_called = True
        raise AssertionError(
            "load_all() must not be used by lazy cache iteration"
        )


def test_iter_observation_cache_uses_repository_iter_years(
    monkeypatch,
) -> None:
    FakeObservationCacheRepository.received_cache_dir = None
    FakeObservationCacheRepository.load_all_called = False

    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationCacheRepository,
    )

    result = list(
        runner.iter_observation_cache()
    )

    assert (
        FakeObservationCacheRepository.received_cache_dir
        == runner.CACHE_DIR
    )
    assert (
        FakeObservationCacheRepository.load_all_called
        is False
    )

    assert [year for year, _ in result] == [
        2023,
        2024,
    ]


class FakeCandidateSource:
    def get_candidates(self):
        from types import SimpleNamespace

        return [
            SimpleNamespace(name="A", filters={}),
            SimpleNamespace(name="B", filters={}),
        ]


class FakeCandidateFilter:
    def apply(
        self,
        observations,
        filters,
        *,
        mask_index=None,
        prefix_mask_state=None,
    ):
        return observations


class FakeIncrementalWalkForward:
    def process_year(
        self,
        *,
        year: int,
        observations,
    ) -> None:
        pass

    def finalize(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "test_year": [2024],
                "mean_r": [0.2],
                "profit_factor": [1.5],
                "count": [100],
            }
        )


class FakeCandidateRanker:
    def rank_frame(
        self,
        frame: pd.DataFrame,
        *,
        excluded_years=None,
    ) -> pd.DataFrame:
        return frame.copy()


class FakeFrameBuilder:
    def build(
        self,
        frame: pd.DataFrame,
    ) -> pd.DataFrame:
        return frame.copy()


def test_main_opens_lazy_cache_stream_for_each_candidate(
    monkeypatch,
    tmp_path: Path,
) -> None:
    iterator_calls: list[int] = []

    def fake_iter_observation_cache():
        iterator_calls.append(1)

        yield (
            2024,
            pd.DataFrame({"value": [1]}),
        )

    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        fake_iter_observation_cache,
    )
    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "CandidateFilter",
        FakeCandidateFilter,
    )
    monkeypatch.setattr(
        runner,
        "IncrementalWalkForward",
        FakeIncrementalWalkForward,
    )
    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeCandidateRanker,
    )
    monkeypatch.setattr(
        runner,
        "CandidateFeatureSummary",
        FakeFrameBuilder,
    )
    monkeypatch.setattr(
        runner,
        "FeatureImportanceReport",
        FakeFrameBuilder,
    )

    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "discovery.csv",
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_discovery_exclusions.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_SUMMARY_OUTPUT_PATH",
        tmp_path / "feature_summary.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_IMPORTANCE_OUTPUT_PATH",
        tmp_path / "feature_importance.csv",
    )
    monkeypatch.setattr(
        runner,
        "INTERACTION_SURVIVAL_OUTPUT_PATH",
        tmp_path / "survival.csv",
    )

    monkeypatch.setattr(
        runner,
        "build_interaction_survival_report",
        lambda observations, *, report: observations.copy(),
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        lambda report, output_path: None,
    )

    runner.main()

    assert len(iterator_calls) == 1
