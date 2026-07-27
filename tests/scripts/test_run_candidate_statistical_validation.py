import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import run_candidate_statistical_validation as runner
from src.research.observations.schema import (
    WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)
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
        pipeline_runner=None,
    ):
        calls.append(
            (
                ranking,
                repository,
                pipeline_runner,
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
        "build_batch_fdr_validator",
        lambda: batch_fdr_validator,
    )

    monkeypatch.setattr(
        runner,
        "build_report_builder",
        lambda: report_builder,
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
    assert calls[1][2] is not None

    assert calls[2][0] == (
        "build_validated_edge_report"
    )

    assert calls[3][0] == (
        "export_validated_edge_report"
    )



def test_build_observation_repository_uses_walk_forward_validation_schema_projection(
    monkeypatch,
) -> None:
    from src.research.observations.schema import (
        WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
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
        is WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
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
        pipeline_runner=None,
    ):
        calls.append(
            (
                ranking,
                repository,
                pipeline_runner,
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



def test_main_accepts_custom_ranking_and_output_paths(
    tmp_path: Path,
    monkeypatch,
) -> None:
    ranking_input_path = (
        tmp_path
        / "candidate_expansion_ranking.csv"
    )
    report_output_path = (
        tmp_path
        / "candidate_expansion_validated_edge_report.csv"
    )

    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "mean_r": [
                0.02,
            ],
        }
    )

    validation_results = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "p_value": [
                0.01,
            ],
        }
    )

    report = pd.DataFrame(
        {
            "candidate": [
                "session=London__atr_regime=high",
            ],
            "adjusted_p_value": [
                0.01,
            ],
            "is_significant": [
                True,
            ],
        }
    )

    repository = object()
    pipeline_runner = object()
    batch_fdr_validator = object()
    report_builder = object()

    calls = []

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
        "build_pipeline_runner",
        lambda: pipeline_runner,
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

    def fake_run_validation_pipeline(
        ranking,
        repository,
        pipeline_runner=None,
    ):
        calls.append(
            (
                "run_validation_pipeline",
                ranking,
                repository,
                pipeline_runner,
            )
        )

        return validation_results

    monkeypatch.setattr(
        runner,
        "run_validation_pipeline",
        fake_run_validation_pipeline,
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

    runner.main(
        ranking_input_path=ranking_input_path,
        validated_edge_report_output_path=(
            report_output_path
        ),
    )

    assert (
        "load_candidate_ranking",
        ranking_input_path,
    ) in calls

    assert (
        "run_validation_pipeline",
        ranking,
        repository,
        pipeline_runner,
    ) in calls

    assert (
        "export_validated_edge_report",
        report,
        report_output_path,
    ) in calls


def test_main_writes_provenance_sidecar_for_validated_edge_report(
    tmp_path: Path,
    monkeypatch,
) -> None:
    ranking_input_path = (
        tmp_path
        / "candidate_discovery_ranking.csv"
    )
    report_output_path = (
        tmp_path
        / "validated_edge_report.csv"
    )
    provenance_output_path = (
        tmp_path
        / "validated_edge_report.provenance.json"
    )

    ranking = pd.DataFrame(
        {
            "candidate": [
                "session=London",
            ],
            "robustness_score": [
                0.8,
            ],
        }
    )
    ranking.to_csv(
        ranking_input_path,
        index=False,
    )

    observation_2015_path = (
        tmp_path
        / "observations_2015.parquet"
    )
    observation_2016_path = (
        tmp_path
        / "observations_2016.parquet"
    )
    observation_2015_path.write_bytes(
        b"fixed-observations-2015"
    )
    observation_2016_path.write_bytes(
        b"fixed-observations-2016"
    )

    cache_file_calls = []

    class StubRepository:
        def cache_files(self) -> list[Path]:
            cache_file_calls.append(True)
            return [
                observation_2015_path,
                observation_2016_path,
            ]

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
            "is_significant": [
                True,
            ],
        }
    )
    fixed_git_commit = "a" * 40

    monkeypatch.setattr(
        runner,
        "get_git_commit",
        lambda: fixed_git_commit,
        raising=False,
    )
    monkeypatch.setattr(
        runner,
        "build_observation_repository",
        StubRepository,
    )
    monkeypatch.setattr(
        runner,
        "build_pipeline_runner",
        object,
    )
    monkeypatch.setattr(
        runner,
        "build_batch_fdr_validator",
        object,
    )
    monkeypatch.setattr(
        runner,
        "build_report_builder",
        object,
    )
    monkeypatch.setattr(
        runner,
        "run_validation_pipeline",
        lambda **kwargs: validation_results,
    )
    monkeypatch.setattr(
        runner,
        "build_validated_edge_report",
        lambda **kwargs: report,
    )

    runner.main(
        ranking_input_path=ranking_input_path,
        validated_edge_report_output_path=(
            report_output_path
        ),
    )

    assert cache_file_calls == [True]

    persisted_report = pd.read_csv(
        report_output_path,
    )
    pd.testing.assert_frame_equal(
        persisted_report,
        report,
    )
    assert list(persisted_report.columns) == [
        "candidate",
        "adjusted_p_value",
        "is_significant",
    ]

    ranking_sha256 = hashlib.sha256(
        ranking_input_path.read_bytes()
    ).hexdigest()
    observation_2015_sha256 = hashlib.sha256(
        observation_2015_path.read_bytes()
    ).hexdigest()
    observation_2016_sha256 = hashlib.sha256(
        observation_2016_path.read_bytes()
    ).hexdigest()

    expected_identity = {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_statistical_validation",
            "version": 1,
        },
        "code": {
            "git_commit": fixed_git_commit,
        },
        "inputs": {
            "candidate_ranking": {
                "sha256": ranking_sha256,
            },
            "observation_partitions": [
                {
                    "year": 2015,
                    "sha256": observation_2015_sha256,
                },
                {
                    "year": 2016,
                    "sha256": observation_2016_sha256,
                },
            ],
        },
        "parameters": {
            "validation_mode": "streaming_walk_forward",
            "first_year_policy": "training_only",
            "fdr_method": "benjamini_hochberg",
            "fdr_alpha": 0.05,
            "observation_columns": list(
                WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS
            ),
        },
    }

    assert provenance_output_path.exists()

    provenance = json.loads(
        provenance_output_path.read_text(
            encoding="utf-8",
        )
    )

    assert provenance["identity"] == expected_identity
    assert provenance["run_id"] == (
        compute_research_run_id(
            expected_identity
        )
    )

    identity_keys = {
        key
        for mapping in (
            expected_identity,
            expected_identity["workflow"],
            expected_identity["code"],
            expected_identity["inputs"],
            expected_identity["parameters"],
            expected_identity["inputs"]["candidate_ranking"],
            *expected_identity["inputs"][
                "observation_partitions"
            ],
        )
        for key in mapping
    }
    excluded_identity_keys = {
        "path",
        "output_path",
        "output_sha256",
        "timestamp",
        "started_at",
        "finished_at",
        "hostname",
        "environment",
        "python",
        "dependencies",
        "sample_size",
        "mean_return",
        "effect_size",
        "statistical_power",
        "p_value",
        "adjusted_p_value",
        "is_significant",
    }

    assert identity_keys.isdisjoint(
        excluded_identity_keys
    )
