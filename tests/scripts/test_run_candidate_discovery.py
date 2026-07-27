import pandas as pd


def test_append_summary_csv_appends_without_duplicate_header(
    tmp_path,
) -> None:
    from scripts.run_candidate_discovery import (
        append_summary_csv,
    )

    output_path = tmp_path / "candidate_summaries.csv"

    first_summary = pd.DataFrame(
        {
            "candidate": ["session=London"],
            "test_year": [2021],
            "mean_r": [0.10],
        }
    )

    second_summary = pd.DataFrame(
        {
            "candidate": ["session=NewYork"],
            "test_year": [2022],
            "mean_r": [0.20],
        }
    )

    append_summary_csv(
        summary=first_summary,
        output_path=output_path,
    )

    append_summary_csv(
        summary=second_summary,
        output_path=output_path,
    )

    result = pd.read_csv(output_path)

    expected = pd.concat(
        [
            first_summary,
            second_summary,
        ],
        ignore_index=True,
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )

    assert (
        output_path.read_text().count(
            "candidate,test_year,mean_r"
        )
        == 1
    )


def test_load_summary_csv_reads_streamed_summaries(
    tmp_path,
) -> None:
    from scripts.run_candidate_discovery import (
        append_summary_csv,
        load_summary_csv,
    )

    output_path = tmp_path / "candidate_summaries.csv"

    append_summary_csv(
        summary=pd.DataFrame(
            {
                "candidate": ["session=London"],
                "test_year": [2021],
                "mean_r": [0.10],
            }
        ),
        output_path=output_path,
    )

    append_summary_csv(
        summary=pd.DataFrame(
            {
                "candidate": ["session=NewYork"],
                "test_year": [2022],
                "mean_r": [0.20],
            }
        ),
        output_path=output_path,
    )

    result = load_summary_csv(output_path)

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=NewYork",
            ],
            "test_year": [
                2021,
                2022,
            ],
            "mean_r": [
                0.10,
                0.20,
            ],
        }
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_main_streams_complete_candidate_lineage_without_pd_concat(
    monkeypatch,
    tmp_path,
) -> None:
    from types import SimpleNamespace

    import scripts.run_candidate_discovery as runner

    streamed_path = tmp_path / "streamed_summaries.csv"
    final_summary = pd.DataFrame(
        {
            "candidate": ["session=London"],
            "test_year": [2021],
            "mean_r": [0.10],
        }
    )

    candidates = [
        SimpleNamespace(
            name="candidate-output",
            filters={},
        ),
        SimpleNamespace(
            name="candidate-zero-support",
            filters={},
        ),
    ]

    class FakeCandidateSource:
        def get_candidates(self):
            return candidates

    class FakeObservationRepository:
        def __init__(self, cache_dir) -> None:
            self.cache_dir = cache_dir

        def cache_files(self):
            return [tmp_path / "observations_2021.parquet"]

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
        instance_count = 0

        def __init__(self) -> None:
            self.has_output = (
                self.__class__.instance_count
                == 0
            )
            self.__class__.instance_count += 1

        def process_year(self, year, observations) -> None:
            pass

        def finalize(self) -> pd.DataFrame:
            if not self.has_output:
                return pd.DataFrame()

            return pd.DataFrame(
                {
                    "test_year": [2021],
                    "mean_r": [0.10],
                }
            )

    class FakeFrameBuilder:
        def rank_frame(
            self,
            frame,
            *,
            excluded_years=None,
        ):
            return frame.copy()

        def build(self, frame):
            return frame.copy()

    appended_summaries = []

    def fake_append_summary_csv(
        summary,
        output_path,
    ) -> None:
        appended_summaries.append(
            (
                summary.copy(),
                output_path,
            )
        )

    def fail_concat(*args, **kwargs):
        raise AssertionError(
            "main() must not accumulate summaries with pd.concat"
        )

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationRepository,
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
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2021,
                    pd.DataFrame({"outcome_value": [0.10]}),
                )
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "append_summary_csv",
        fake_append_summary_csv,
    )
    monkeypatch.setattr(
        runner,
        "load_summary_csv",
        lambda input_path: final_summary.copy(),
    )
    monkeypatch.setattr(
        runner.pd,
        "concat",
        fail_concat,
    )

    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeFrameBuilder,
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
        "build_interaction_survival_report",
        lambda observations, report: observations.copy(),
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        lambda report, output_path: None,
    )

    monkeypatch.setattr(
        runner,
        "SUMMARY_STREAM_PATH",
        streamed_path,
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "TIMING_OUTPUT_PATH",
        tmp_path / "candidate_timing.csv",
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_exclusions.csv",
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "candidate_discovery_walk_forward.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "candidate_discovery_ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FORWARD_REPORT_OUTPUT_PATH",
        tmp_path / "candidate_discovery_forward_report.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_SUMMARY_OUTPUT_PATH",
        tmp_path / "candidate_feature_summary.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_IMPORTANCE_OUTPUT_PATH",
        tmp_path / "candidate_feature_importance.csv",
    )
    monkeypatch.setattr(
        runner,
        "INTERACTION_SURVIVAL_OUTPUT_PATH",
        tmp_path / "interaction_survival_report.csv",
    )
    runner.main()

    assert len(appended_summaries) == 1

    appended_summary, appended_path = appended_summaries[0]

    assert appended_path == streamed_path
    assert appended_summary["candidate"].tolist() == [
        "candidate-output"
    ]

    exclusions = pd.read_csv(
        runner.EXCLUSION_OUTPUT_PATH
    )
    expected_exclusions = pd.DataFrame(
        [
            {
                "candidate": "candidate-zero-support",
                "reason": "zero_support",
            }
        ]
    )
    pd.testing.assert_frame_equal(
        exclusions,
        expected_exclusions,
    )

    loaded_candidates = {
        candidate.name
        for candidate in candidates
    }
    output_candidates = set(
        appended_summary["candidate"]
    )
    excluded_candidates = set(
        exclusions["candidate"]
    )

    assert loaded_candidates == (
        output_candidates
        | excluded_candidates
    )
    assert output_candidates.isdisjoint(
        excluded_candidates
    )


def test_build_candidate_timing_record_returns_expected_schema() -> None:
    from scripts.run_candidate_discovery import (
        build_candidate_timing_record,
    )

    result = build_candidate_timing_record(
        candidate="session=London",
        filter_seconds=1.25,
        process_seconds=2.50,
        finalize_seconds=0.75,
    )

    expected = {
        "candidate": "session=London",
        "filter_seconds": 1.25,
        "process_seconds": 2.50,
        "finalize_seconds": 0.75,
        "total_seconds": 4.50,
    }

    assert result == expected


def test_append_candidate_timing_csv_appends_without_duplicate_header(
    tmp_path,
) -> None:
    from scripts.run_candidate_discovery import (
        append_candidate_timing_csv,
    )

    output_path = tmp_path / "candidate_timing.csv"

    append_candidate_timing_csv(
        record={
            "candidate": "session=London",
            "filter_seconds": 1.25,
            "process_seconds": 2.50,
            "finalize_seconds": 0.75,
            "total_seconds": 4.50,
        },
        output_path=output_path,
    )

    append_candidate_timing_csv(
        record={
            "candidate": "session=NewYork",
            "filter_seconds": 1.00,
            "process_seconds": 2.00,
            "finalize_seconds": 0.50,
            "total_seconds": 3.50,
        },
        output_path=output_path,
    )

    result = pd.read_csv(output_path)

    expected = pd.DataFrame(
        [
            {
                "candidate": "session=London",
                "filter_seconds": 1.25,
                "process_seconds": 2.50,
                "finalize_seconds": 0.75,
                "total_seconds": 4.50,
            },
            {
                "candidate": "session=NewYork",
                "filter_seconds": 1.00,
                "process_seconds": 2.00,
                "finalize_seconds": 0.50,
                "total_seconds": 3.50,
            },
        ]
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )

    assert (
        output_path.read_text().count(
            "candidate,filter_seconds,process_seconds,"
            "finalize_seconds,total_seconds"
        )
        == 1
    )


def test_main_writes_candidate_timing_record(
    monkeypatch,
    tmp_path,
) -> None:
    from types import SimpleNamespace

    import scripts.run_candidate_discovery as runner

    candidate = SimpleNamespace(
        name="session=London",
        filters={},
    )

    class FakeCandidateSource:
        def get_candidates(self):
            return [candidate]

    class FakeObservationRepository:
        def __init__(self, cache_dir) -> None:
            self.cache_dir = cache_dir

        def cache_files(self):
            return [
                tmp_path / "observations_2021.parquet",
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
        def process_year(self, year, observations) -> None:
            pass

        def finalize(self) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "test_year": [2021],
                    "mean_r": [0.10],
                }
            )

    class FakeFrameBuilder:
        def rank_frame(
            self,
            frame,
            *,
            excluded_years=None,
        ):
            return frame.copy()

        def build(self, frame):
            return frame.copy()

    timing_records = []

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationRepository,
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
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2021,
                    pd.DataFrame(
                        {
                            "outcome_value": [0.10],
                        }
                    ),
                )
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "append_summary_csv",
        lambda summary, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "load_summary_csv",
        lambda input_path: pd.DataFrame(
            {
                "candidate": ["session=London"],
                "test_year": [2021],
                "mean_r": [0.10],
            }
        ),
    )
    monkeypatch.setattr(
        runner,
        "append_candidate_timing_csv",
        lambda record, output_path: timing_records.append(
            (
                record,
                output_path,
            )
        ),
    )

    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeFrameBuilder,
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
        "build_interaction_survival_report",
        lambda observations, report: observations.copy(),
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        lambda report, output_path: None,
    )

    monkeypatch.setattr(
        runner,
        "SUMMARY_STREAM_PATH",
        tmp_path / "summary_stream.csv",
    )
    monkeypatch.setattr(
        runner,
        "TIMING_OUTPUT_PATH",
        tmp_path / "candidate_timing.csv",
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_discovery_exclusions.csv",
    )
    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "candidate_discovery_walk_forward.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "candidate_discovery_ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FORWARD_REPORT_OUTPUT_PATH",
        tmp_path / "candidate_discovery_forward_report.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_SUMMARY_OUTPUT_PATH",
        tmp_path / "candidate_feature_summary.csv",
    )
    monkeypatch.setattr(
        runner,
        "FEATURE_IMPORTANCE_OUTPUT_PATH",
        tmp_path / "candidate_feature_importance.csv",
    )
    monkeypatch.setattr(
        runner,
        "INTERACTION_SURVIVAL_OUTPUT_PATH",
        tmp_path / "interaction_survival_report.csv",
    )

    runner.main()

    assert len(timing_records) == 1

    record, output_path = timing_records[0]

    assert output_path == runner.TIMING_OUTPUT_PATH
    assert record["candidate"] == "session=London"
    assert set(record) == {
        "candidate",
        "filter_seconds",
        "process_seconds",
        "finalize_seconds",
        "total_seconds",
    }


def test_main_reuses_mask_index_for_each_observation_year(
    monkeypatch,
    tmp_path,
) -> None:
    from types import SimpleNamespace

    import scripts.run_candidate_discovery as runner

    candidates = [
        SimpleNamespace(
            name="session=Asia",
            filters={"session": "Asia"},
        ),
        SimpleNamespace(
            name="session=Asia__weekday=Monday",
            filters={
                "session": "Asia",
                "weekday": "Monday",
            },
        ),
    ]

    observations = pd.DataFrame(
        {
            "session": ["Asia", "London"],
            "weekday": ["Monday", "Tuesday"],
            "outcome_value": [0.10, -0.10],
        }
    )

    class FakeCandidateSource:
        def get_candidates(self):
            return candidates

    class FakeObservationRepository:
        def __init__(self, cache_dir) -> None:
            self.cache_dir = cache_dir

        def cache_files(self):
            return [
                tmp_path / "observations_2021.parquet",
            ]

    class SpyMaskIndex:
        instances = []

        def __init__(self, observations) -> None:
            self.observation_id = id(observations)
            self.__class__.instances.append(self)

        def get(
            self,
            observations,
            column,
            value,
        ):
            return observations[column].eq(value)

    class FakeIncrementalWalkForward:
        def process_year(self, year, observations) -> None:
            pass

        def finalize(self) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "test_year": [2021],
                    "mean_r": [0.10],
                }
            )

    class FakeFrameBuilder:
        def rank_frame(
            self,
            frame,
            *,
            excluded_years=None,
        ):
            return frame.copy()

        def build(self, frame):
            return frame.copy()

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationRepository,
    )
    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2021,
                    observations,
                )
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "CandidateMaskIndex",
        SpyMaskIndex,
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "IncrementalWalkForward",
        FakeIncrementalWalkForward,
    )
    monkeypatch.setattr(
        runner,
        "append_summary_csv",
        lambda summary, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "append_candidate_timing_csv",
        lambda record, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "load_summary_csv",
        lambda input_path: pd.DataFrame(
            {
                "candidate": ["session=Asia"],
                "test_year": [2021],
                "mean_r": [0.10],
            }
        ),
    )
    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeFrameBuilder,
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
        "build_interaction_survival_report",
        lambda observations, report: observations.copy(),
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        lambda report, output_path: None,
    )

    monkeypatch.setattr(
        runner,
        "SUMMARY_STREAM_PATH",
        tmp_path / "summary_stream.csv",
    )
    monkeypatch.setattr(
        runner,
        "TIMING_OUTPUT_PATH",
        tmp_path / "timing.csv",
    )
    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "walk_forward.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FORWARD_REPORT_OUTPUT_PATH",
        tmp_path / "forward_report.csv",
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
        tmp_path / "interaction_survival.csv",
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_exclusions.csv",
    )

    runner.main()

    assert len(SpyMaskIndex.instances) == 1
    assert (
        SpyMaskIndex.instances[0].observation_id
        == id(observations)
    )


def test_main_scopes_prefix_mask_state_to_each_observation_year(
    monkeypatch,
    tmp_path,
) -> None:
    from types import SimpleNamespace

    import scripts.run_candidate_discovery as runner

    candidates = [
        SimpleNamespace(
            name="session=Asia",
            filters={
                "session": "Asia",
            },
        ),
        SimpleNamespace(
            name="session=Asia__weekday=Monday",
            filters={
                "session": "Asia",
                "weekday": "Monday",
            },
        ),
    ]

    observations_2021 = pd.DataFrame(
        {
            "session": ["Asia", "London"],
            "weekday": ["Monday", "Tuesday"],
            "outcome_value": [0.10, -0.10],
        }
    )
    observations_2022 = observations_2021.copy()

    class FakeCandidateSource:
        def get_candidates(self):
            return candidates

    class FakeObservationRepository:
        def __init__(self, cache_dir) -> None:
            self.cache_dir = cache_dir

        def cache_files(self):
            return [
                tmp_path / "observations_2021.parquet",
                tmp_path / "observations_2022.parquet",
            ]

    class FakeMaskIndex:
        def __init__(self, observations) -> None:
            self.observations = observations

    class SpyPrefixMaskState:
        instances = []

        def __init__(self) -> None:
            self.__class__.instances.append(self)

    received_states = []

    class SpyCandidateFilter:
        def apply(
            self,
            observations,
            filters,
            *,
            mask_index=None,
            prefix_mask_state=None,
        ):
            received_states.append(
                (
                    id(observations),
                    prefix_mask_state,
                )
            )
            return observations

    class FakeIncrementalWalkForward:
        def process_year(self, year, observations) -> None:
            pass

        def finalize(self) -> pd.DataFrame:
            return pd.DataFrame(
                {
                    "test_year": [2021],
                    "mean_r": [0.10],
                }
            )

    class FakeFrameBuilder:
        def rank_frame(
            self,
            frame,
            *,
            excluded_years=None,
        ):
            return frame.copy()

        def build(self, frame):
            return frame.copy()

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationRepository,
    )
    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2021,
                    observations_2021,
                ),
                (
                    2022,
                    observations_2022,
                ),
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "CandidateMaskIndex",
        FakeMaskIndex,
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "CandidatePrefixMaskState",
        SpyPrefixMaskState,
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "CandidateFilter",
        SpyCandidateFilter,
    )
    monkeypatch.setattr(
        runner,
        "IncrementalWalkForward",
        FakeIncrementalWalkForward,
    )
    monkeypatch.setattr(
        runner,
        "append_summary_csv",
        lambda summary, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "append_candidate_timing_csv",
        lambda record, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "load_summary_csv",
        lambda input_path: pd.DataFrame(
            {
                "candidate": ["session=Asia"],
                "test_year": [2021],
                "mean_r": [0.10],
            }
        ),
    )
    monkeypatch.setattr(
        runner,
        "CandidateRanker",
        FakeFrameBuilder,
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
        "build_interaction_survival_report",
        lambda observations, report: observations.copy(),
    )
    monkeypatch.setattr(
        runner,
        "export_interaction_survival_report",
        lambda report, output_path: None,
    )

    monkeypatch.setattr(
        runner,
        "SUMMARY_STREAM_PATH",
        tmp_path / "summary_stream.csv",
    )
    monkeypatch.setattr(
        runner,
        "TIMING_OUTPUT_PATH",
        tmp_path / "timing.csv",
    )
    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "walk_forward.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FORWARD_REPORT_OUTPUT_PATH",
        tmp_path / "forward_report.csv",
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
        tmp_path / "interaction_survival.csv",
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_exclusions.csv",
    )

    runner.main()

    assert len(SpyPrefixMaskState.instances) == 2
    assert len(received_states) == 4

    first_year_states = {
        state
        for observation_id, state in received_states
        if observation_id == id(observations_2021)
    }
    second_year_states = {
        state
        for observation_id, state in received_states
        if observation_id == id(observations_2022)
    }

    assert len(first_year_states) == 1
    assert len(second_year_states) == 1
    assert first_year_states != second_year_states


def test_split_candidate_filters_separates_walk_forward_regimes() -> None:
    from scripts.run_candidate_discovery import (
        split_candidate_filters,
    )

    static_filters, walk_forward_filters = (
        split_candidate_filters(
            {
                "session": "Asia",
                "atr_regime": "high",
                "range_compression_regime": "compressed",
                "parkinson_volatility_regime": "high",
            }
        )
    )

    assert static_filters == {
        "session": "Asia",
    }

    assert walk_forward_filters == {
        "atr_regime": "high",
        "range_compression_regime": "compressed",
        "parkinson_volatility_regime": "high",
    }


def test_main_separates_walk_forward_regime_filters_before_masking(
    monkeypatch,
    tmp_path,
) -> None:
    from scripts import run_candidate_discovery as runner

    received_filters = []
    received_candidate_filters = []

    class FakeCandidate:
        name = (
            "session=Asia"
            "__range_compression_regime=compressed"
        )
        filters = {
            "session": "Asia",
            "range_compression_regime": "compressed",
        }

    class FakeCandidateSource:
        def get_candidates(self):
            return [FakeCandidate()]

    class FakeObservationRepository:
        def __init__(self, cache_dir) -> None:
            pass

        def cache_files(self):
            return [
                tmp_path / "observations_2024.parquet"
            ]

    class FakeMaskIndex:
        def __init__(self, observations) -> None:
            pass

    class FakePrefixMaskState:
        pass

    class FakeCandidateFilter:
        def apply(
            self,
            observations,
            filters,
            *,
            mask_index=None,
            prefix_mask_state=None,
        ):
            received_filters.append(filters)
            return observations

    class FakeIncrementalWalkForward:
        def process_year(
            self,
            year,
            observations,
            candidate_filter=None,
        ):
            received_candidate_filters.append(
                candidate_filter
            )

        def finalize(self):
            return pd.DataFrame(
                {
                    "candidate": [
                        "session=Asia__range_compression_regime=compressed"
                    ],
                    "count": [10],
                    "mean_r": [0.1],
                    "profit_factor": [1.5],
                    "test_year": [2024],
                }
            )

    monkeypatch.setattr(
        runner,
        "load_candidate_source",
        lambda: FakeCandidateSource(),
    )
    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        FakeObservationRepository,
    )
    monkeypatch.setattr(
        runner,
        "iter_observation_cache",
        lambda: iter(
            [
                (
                    2024,
                    pd.DataFrame(
                        {
                            "session": ["Asia"],
                            "outcome_value": [1.0],
                        }
                    ),
                )
            ]
        ),
    )
    monkeypatch.setattr(
        runner,
        "CandidateMaskIndex",
        FakeMaskIndex,
    )
    monkeypatch.setattr(
        runner,
        "CandidatePrefixMaskState",
        FakePrefixMaskState,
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
        "append_summary_csv",
        lambda summary, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "append_candidate_timing_csv",
        lambda record, output_path: None,
    )
    monkeypatch.setattr(
        runner,
        "load_summary_csv",
        lambda input_path: pd.DataFrame(
            {
                "candidate": [
                    "session=Asia__range_compression_regime=compressed"
                ],
                "count": [10],
                "mean_r": [0.1],
                "profit_factor": [1.5],
                "test_year": [2024],
            }
        ),
    )

    monkeypatch.setattr(
        runner,
        "SUMMARY_STREAM_PATH",
        tmp_path / "summary_stream.csv",
    )
    monkeypatch.setattr(
        runner,
        "TIMING_OUTPUT_PATH",
        tmp_path / "timing.csv",
    )
    monkeypatch.setattr(
        runner,
        "OUTPUT_PATH",
        tmp_path / "walk_forward.csv",
    )
    monkeypatch.setattr(
        runner,
        "RANKING_OUTPUT_PATH",
        tmp_path / "ranking.csv",
    )
    monkeypatch.setattr(
        runner,
        "FORWARD_REPORT_OUTPUT_PATH",
        tmp_path / "forward_report.csv",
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
        tmp_path / "interaction_survival.csv",
    )
    monkeypatch.setattr(
        runner,
        "EXCLUSION_OUTPUT_PATH",
        tmp_path / "candidate_exclusions.csv",
    )

    runner.main()

    assert received_filters == [
        {
            "session": "Asia",
        }
    ]

    assert received_candidate_filters == [
        {
            "range_compression_regime": "compressed",
        }
    ]
