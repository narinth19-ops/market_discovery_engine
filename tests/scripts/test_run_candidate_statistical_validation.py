from pathlib import Path

import pandas as pd
import pytest

from scripts import run_candidate_statistical_validation as runner
from src.research.statistics.validation.result import (
    StatisticalValidationResult,
)


def test_load_candidate_ranking_requires_candidate_column(
    tmp_path: Path,
) -> None:
    ranking_path = tmp_path / "candidate_discovery_ranking.csv"

    pd.DataFrame(
        {
            "robustness_score": [
                0.72,
            ],
        }
    ).to_csv(
        ranking_path,
        index=False,
    )

    with pytest.raises(
        ValueError,
        match="candidate",
    ):
        runner.load_candidate_ranking(
            ranking_path,
        )


def test_load_candidate_ranking_returns_ranking_frame(
    tmp_path: Path,
) -> None:
    ranking_path = tmp_path / "candidate_discovery_ranking.csv"

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "robustness_score": [
                0.72,
            ],
        }
    )

    expected.to_csv(
        ranking_path,
        index=False,
    )

    result = runner.load_candidate_ranking(
        ranking_path,
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_collect_candidate_outcomes_streams_years_and_reuses_candidate_filter() -> None:
    first_year = pd.DataFrame(
        {
            "outcome_value": [
                1.0,
                -1.0,
                0.5,
            ],
            "session": [
                "London",
                "Asia",
                "London",
            ],
        }
    )
    second_year = pd.DataFrame(
        {
            "outcome_value": [
                -0.5,
                2.0,
            ],
            "session": [
                "Asia",
                "London",
            ],
        }
    )

    class SpyRepository:
        def __init__(self) -> None:
            self.iter_years_calls = 0

        def iter_years(self):
            self.iter_years_calls += 1
            yield 2023, first_year
            yield 2024, second_year

        def load_all(self):
            raise AssertionError(
                "load_all() must not be used"
            )

    parsed_candidates = []

    def candidate_parser(
        candidate: str,
    ) -> dict[str, str]:
        parsed_candidates.append(candidate)

        return {
            "session": "London",
        }

    class StubCandidateFilter:
        def __init__(self) -> None:
            self.calls = []

        def apply(
            self,
            data: pd.DataFrame,
            filters,
        ) -> pd.DataFrame:
            self.calls.append(
                (
                    data,
                    filters,
                )
            )

            return data.loc[
                data["session"].eq(
                    filters["session"]
                )
            ].copy()

    repository = SpyRepository()
    candidate_filter = StubCandidateFilter()

    result = runner.collect_candidate_outcomes(
        candidate="session=London",
        repository=repository,
        candidate_parser=candidate_parser,
        candidate_filter=candidate_filter,
    )

    pd.testing.assert_series_equal(
        result,
        pd.Series(
            [
                1.0,
                0.5,
                2.0,
            ],
            name="outcome_value",
        ),
    )

    assert repository.iter_years_calls == 1

    assert parsed_candidates == [
        "session=London",
    ]

    assert candidate_filter.calls == [
        (
            first_year,
            {
                "session": "London",
            },
        ),
        (
            second_year,
            {
                "session": "London",
            },
        ),
    ]


def test_validate_ranked_candidates_uses_existing_adapter_contract(
    monkeypatch,
) -> None:
    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=Asia",
            ],
            "robustness_score": [
                0.80,
                0.65,
            ],
        }
    )

    outcomes_by_candidate = {
        "session=London": pd.Series(
            [
                1.0,
                0.5,
            ]
        ),
        "session=Asia": pd.Series(
            [
                -1.0,
                0.25,
            ]
        ),
    }

    def fake_collect_candidate_outcomes(
        candidate,
        repository,
        candidate_parser,
        candidate_filter,
    ):
        return outcomes_by_candidate[
            candidate
        ]

    monkeypatch.setattr(
        runner,
        "collect_candidate_outcomes",
        fake_collect_candidate_outcomes,
    )

    class StubValidationAdapter:
        def __init__(self) -> None:
            self.calls = []

        def validate_candidate(
            self,
            candidate: str,
            outcomes: pd.Series,
        ) -> StatisticalValidationResult:
            self.calls.append(
                (
                    candidate,
                    outcomes,
                )
            )

            return StatisticalValidationResult(
                candidate=candidate,
                sample_size=2,
                mean_return=0.75,
                effect_size=1.5,
                p_value=0.01,
                adjusted_p_value=None,
                is_significant=None,
                methods_applied=(
                    "one_sample_edge_test",
                ),
            )

    adapter = StubValidationAdapter()

    result = runner.validate_ranked_candidates(
        ranking=ranking,
        repository=object(),
        candidate_parser=object(),
        candidate_filter=object(),
        validation_adapter=adapter,
    )

    assert [
        call[0]
        for call in adapter.calls
    ] == [
        "session=London",
        "session=Asia",
    ]

    pd.testing.assert_series_equal(
        adapter.calls[0][1],
        outcomes_by_candidate[
            "session=London"
        ],
    )

    pd.testing.assert_series_equal(
        adapter.calls[1][1],
        outcomes_by_candidate[
            "session=Asia"
        ],
    )

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London",
                "session=Asia",
            ],
            "sample_size": [
                2,
                2,
            ],
            "mean_return": [
                0.75,
                0.75,
            ],
            "effect_size": [
                1.5,
                1.5,
            ],
            "p_value": [
                0.01,
                0.01,
            ],
            "adjusted_p_value": [
                None,
                None,
            ],
            "is_significant": [
                None,
                None,
            ],
            "methods_applied": [
                (
                    "one_sample_edge_test",
                ),
                (
                    "one_sample_edge_test",
                ),
            ],
        }
    )

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_build_validated_edge_report_applies_fdr_before_report_builder() -> None:
    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "robustness_score": [
                0.80,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    corrected_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "p_value": [
                0.01,
            ],
            "adjusted_p_value": [
                0.01,
            ],
            "is_significant": [
                True,
            ],
        }
    )

    expected_report = ranking.merge(
        corrected_results,
        on="candidate",
        how="left",
    )

    class StubBatchFDRValidator:
        def __init__(self) -> None:
            self.received = None

        def validate(
            self,
            results: pd.DataFrame,
        ) -> pd.DataFrame:
            self.received = results

            return corrected_results

    class StubReportBuilder:
        def __init__(self) -> None:
            self.received = None

        def build(
            self,
            ranking_results: pd.DataFrame,
            validation_results: pd.DataFrame,
        ) -> pd.DataFrame:
            self.received = (
                ranking_results,
                validation_results,
            )

            return expected_report

    batch_fdr_validator = StubBatchFDRValidator()
    report_builder = StubReportBuilder()

    result = runner.build_validated_edge_report(
        ranking=ranking,
        validation_results=validation_results,
        batch_fdr_validator=batch_fdr_validator,
        report_builder=report_builder,
    )

    assert batch_fdr_validator.received is validation_results

    assert report_builder.received == (
        ranking,
        corrected_results,
    )

    pd.testing.assert_frame_equal(
        result,
        expected_report,
    )


def test_export_validated_edge_report_writes_csv(
    tmp_path: Path,
) -> None:
    report = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "adjusted_p_value": [
                0.02,
            ],
            "is_significant": [
                True,
            ],
        }
    )

    output_path = (
        tmp_path
        / "nested"
        / "validated_edge_report.csv"
    )

    runner.export_validated_edge_report(
        report=report,
        output_path=output_path,
    )

    assert output_path.exists()

    result = pd.read_csv(
        output_path,
    )

    pd.testing.assert_frame_equal(
        result,
        report,
    )


def test_main_runs_statistical_validation_pipeline(
    monkeypatch,
) -> None:
    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    report = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "adjusted_p_value": [
                0.01,
            ],
        }
    )

    repository = object()
    candidate_parser = object()
    candidate_filter = object()
    validation_adapter = object()
    batch_fdr_validator = object()
    report_builder = object()

    calls = []

    def fake_run_validation_pipeline(
        ranking,
        repository,
    ):
        calls.append(
            (
                ranking,
                repository,
            )
        )

        return validation_results

    monkeypatch.setattr(
        runner,
        "run_validation_pipeline",
        fake_run_validation_pipeline,
    )

    monkeypatch.setattr(
        runner,
        "load_candidate_ranking",
        lambda path: (
            calls.append(
                (
                    "load_candidate_ranking",
                    path,
                )
            )
            or ranking
        ),
    )

    monkeypatch.setattr(
        runner,
        "build_observation_repository",
        lambda: repository,
    )

    monkeypatch.setattr(
        runner,
        "build_candidate_parser",
        lambda: candidate_parser,
    )

    monkeypatch.setattr(
        runner,
        "build_candidate_filter",
        lambda: candidate_filter,
    )

    monkeypatch.setattr(
        runner,
        "build_validation_adapter",
        lambda: validation_adapter,
    )

    monkeypatch.setattr(
        runner,
        "build_batch_fdr_validator",
        lambda: batch_fdr_validator,
    )

    monkeypatch.setattr(
        runner,
        "build_report_builder",
        lambda: report_builder,
    )

    def fake_validate_ranked_candidates(
        ranking,
        repository,
        candidate_parser,
        candidate_filter,
        validation_adapter,
    ):
        calls.append(
            (
                "validate_ranked_candidates",
                ranking,
                repository,
                candidate_parser,
                candidate_filter,
                validation_adapter,
            )
        )

        return validation_results

    monkeypatch.setattr(
        runner,
        "validate_ranked_candidates",
        fake_validate_ranked_candidates,
    )

    def fake_build_validated_edge_report(
        ranking,
        validation_results,
        batch_fdr_validator,
        report_builder,
    ):
        calls.append(
            (
                "build_validated_edge_report",
                ranking,
                validation_results,
                batch_fdr_validator,
                report_builder,
            )
        )

        return report

    monkeypatch.setattr(
        runner,
        "build_validated_edge_report",
        fake_build_validated_edge_report,
    )

    def fake_export_validated_edge_report(
        report,
        output_path,
    ) -> None:
        calls.append(
            (
                "export_validated_edge_report",
                report,
                output_path,
            )
        )

    monkeypatch.setattr(
        runner,
        "export_validated_edge_report",
        fake_export_validated_edge_report,
    )

    runner.main()

    print("DEBUG CALLS:")
    for i, call in enumerate(calls):
        print(i, type(call), call)

    assert calls[0] == (
        "load_candidate_ranking",
        runner.RANKING_INPUT_PATH,
    )

    pd.testing.assert_frame_equal(
        calls[1][0],
        ranking,
    )

    assert calls[1][1] is repository

    assert calls[2][0] == (
        "build_validated_edge_report"
    )

    assert calls[3][0] == (
        "export_validated_edge_report"
    )



def test_build_observation_repository_uses_statistical_validation_schema_projection(
    monkeypatch,
) -> None:
    from src.research.observations.schema import (
        STATISTICAL_VALIDATION_OBSERVATION_COLUMNS,
    )

    received = {}

    class SpyObservationCacheRepository:
        def __init__(
            self,
            cache_dir,
            columns,
        ) -> None:
            received["cache_dir"] = cache_dir
            received["columns"] = columns

    monkeypatch.setattr(
        runner,
        "ObservationCacheRepository",
        SpyObservationCacheRepository,
    )

    result = runner.build_observation_repository()

    assert isinstance(
        result,
        SpyObservationCacheRepository,
    )
    assert received["cache_dir"] == runner.CACHE_DIR
    assert (
        received["columns"]
        is STATISTICAL_VALIDATION_OBSERVATION_COLUMNS
    )


def test_build_validation_results_uses_pipeline_runner(
    monkeypatch,
):
    import scripts.run_candidate_statistical_validation as runner

    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
        }
    )

    expected = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    calls = []

    class StubPipelineRunner:
        def run(
            self,
            received_ranking,
            received_repository,
        ):
            calls.append(
                (
                    received_ranking,
                    received_repository,
                )
            )

            return expected

    result = runner.run_validation_pipeline(
        ranking=ranking,
        repository=object(),
        pipeline_runner=StubPipelineRunner(),
    )

    assert calls[0][0] is ranking

    pd.testing.assert_frame_equal(
        result,
        expected,
    )


def test_main_uses_validation_pipeline(
    monkeypatch,
):
    import scripts.run_candidate_statistical_validation as runner

    calls = []

    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    monkeypatch.setattr(
        runner,
        "load_candidate_ranking",
        lambda _: ranking,
    )

    def fake_run_validation_pipeline(
        ranking,
        repository,
    ):
        calls.append(
            (
                ranking,
                repository,
            )
        )

        return validation_results

    monkeypatch.setattr(
        runner,
        "run_validation_pipeline",
        fake_run_validation_pipeline,
    )

    monkeypatch.setattr(
        runner,
        "validate_ranked_candidates",
        lambda *args, **kwargs: (
            (_ for _ in ()).throw(
                AssertionError(
                    "main must not call validate_ranked_candidates"
                )
            )
        ),
    )

    monkeypatch.setattr(
        runner,
        "build_observation_repository",
        lambda: object(),
    )

    monkeypatch.setattr(
        runner,
        "build_batch_fdr_validator",
        lambda: object(),
    )

    monkeypatch.setattr(
        runner,
        "build_report_builder",
        lambda: object(),
    )

    monkeypatch.setattr(
        runner,
        "build_validated_edge_report",
        lambda **kwargs: pd.DataFrame(),
    )

    monkeypatch.setattr(
        runner,
        "export_validated_edge_report",
        lambda **kwargs: None,
    )

    runner.main()

    assert len(calls) == 1
