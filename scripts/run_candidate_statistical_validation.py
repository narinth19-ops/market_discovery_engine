import hashlib
import json
from pathlib import Path
import subprocess
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.observations.schema import (
    WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
)
from src.research.provenance.canonical import (
    compute_research_run_id,
)
from src.research.statistics.validation.batch_fdr_validator import (
    BatchFDRValidator,
)
from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
)
from src.research.statistics.validation.cached_candidate_validation_runner import (
    CachedCandidateValidationRunner,
)
from src.research.statistics.validation.streaming_candidate_validation_runner import (
    StreamingCandidateValidationRunner,
)
from src.research.statistics.validation.walk_forward_outcome_cache import (
    WalkForwardOutcomeCacheBuilder,
)
from src.research.statistics.validation.report import (
    ValidatedEdgeReportBuilder,
)


CACHE_DIR = Path(
    "data/cache/observations"
)

RANKING_INPUT_PATH = Path(
    "results/candidate_discovery_ranking.csv"
)

VALIDATED_EDGE_REPORT_OUTPUT_PATH = Path(
    "results/validated_edge_report.csv"
)


def hash_file(
    path: Path,
    *,
    chunk_size: int = 1024 * 1024,
) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as input_file:
        for chunk in iter(
            lambda: input_file.read(chunk_size),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def get_git_commit() -> str:
    return subprocess.check_output(
        [
            "git",
            "rev-parse",
            "HEAD",
        ],
        text=True,
    ).strip()


def build_provenance_identity(
    *,
    ranking_input_path: Path,
    observation_paths: list[Path],
) -> dict:
    ordered_partitions = sorted(
        (
            (
                int(path.stem.rsplit("_", 1)[-1]),
                path,
            )
            for path in observation_paths
        ),
        key=lambda partition: partition[0],
    )

    return {
        "schema_version": 1,
        "workflow": {
            "name": "candidate_statistical_validation",
            "version": 1,
        },
        "code": {
            "git_commit": get_git_commit(),
        },
        "inputs": {
            "candidate_ranking": {
                "sha256": hash_file(
                    ranking_input_path
                ),
            },
            "observation_partitions": [
                {
                    "year": year,
                    "sha256": hash_file(path),
                }
                for year, path in ordered_partitions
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


def export_provenance_sidecar(
    *,
    report_output_path: Path,
    identity: dict,
) -> None:
    provenance_output_path = (
        report_output_path.with_suffix(
            ".provenance.json"
        )
    )
    provenance = {
        "schema_version": 1,
        "run_id": compute_research_run_id(
            identity
        ),
        "identity": identity,
    }

    provenance_output_path.write_text(
        json.dumps(
            provenance,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


def run_validation_pipeline(
    ranking: pd.DataFrame,
    repository,
    pipeline_runner=None,
) -> pd.DataFrame:
    runner = (
        pipeline_runner
        or StatisticalValidationPipelineRunner()
    )

    return runner.run(
        ranking,
        repository,
    )



def load_candidate_ranking(
    path: Path,
) -> pd.DataFrame:
    ranking = pd.read_csv(
        path,
    )

    if "candidate" not in ranking.columns:
        raise ValueError(
            "Candidate ranking must contain a 'candidate' column."
        )

    return ranking


def build_observation_repository() -> ObservationCacheRepository:
    return ObservationCacheRepository(
        cache_dir=CACHE_DIR,
        columns=WALK_FORWARD_VALIDATION_OBSERVATION_COLUMNS,
    )


def build_pipeline_runner() -> StatisticalValidationPipelineRunner:
    return StatisticalValidationPipelineRunner(
        streaming_validation_runner=StreamingCandidateValidationRunner(),
    )


def build_batch_fdr_validator() -> BatchFDRValidator:
    return BatchFDRValidator()


def build_report_builder() -> ValidatedEdgeReportBuilder:
    return ValidatedEdgeReportBuilder()


def build_validated_edge_report(
    ranking: pd.DataFrame,
    validation_results: pd.DataFrame,
    batch_fdr_validator,
    report_builder,
) -> pd.DataFrame:
    corrected_results = batch_fdr_validator.validate(
        validation_results,
    )

    return report_builder.build(
        ranking,
        corrected_results,
    )


def export_validated_edge_report(
    report: pd.DataFrame,
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report.to_csv(
        output_path,
        index=False,
    )


def main(
    *,
    ranking_input_path: Path = RANKING_INPUT_PATH,
    validated_edge_report_output_path: Path = (
        VALIDATED_EDGE_REPORT_OUTPUT_PATH
    ),
) -> None:
    ranking = load_candidate_ranking(
        ranking_input_path,
    )

    repository = build_observation_repository()
    batch_fdr_validator = build_batch_fdr_validator()
    report_builder = build_report_builder()

    validation_results = run_validation_pipeline(
        ranking=ranking,
        repository=repository,
        pipeline_runner=build_pipeline_runner(),
    )

    report = build_validated_edge_report(
        ranking=ranking,
        validation_results=validation_results,
        batch_fdr_validator=batch_fdr_validator,
        report_builder=report_builder,
    )

    export_validated_edge_report(
        report=report,
        output_path=validated_edge_report_output_path,
    )

    if hasattr(repository, "cache_files"):
        identity = build_provenance_identity(
            ranking_input_path=ranking_input_path,
            observation_paths=list(
                repository.cache_files()
            ),
        )
        export_provenance_sidecar(
            report_output_path=(
                validated_edge_report_output_path
            ),
            identity=identity,
        )


if __name__ == "__main__":
    main()
