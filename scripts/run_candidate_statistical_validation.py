from pathlib import Path
from typing import Callable

import pandas as pd

from src.research.candidate.filters import CandidateFilter
from src.research.observations.repository import (
    ObservationCacheRepository,
)
from src.research.observations.schema import (
    STATISTICAL_VALIDATION_OBSERVATION_COLUMNS,
)
from src.research.reporting.interaction_expander import (
    InteractionExpander,
)
from src.research.statistics.validation.batch_fdr_validator import (
    BatchFDRValidator,
)
from src.research.statistics.validation.ranking_validation import (
    RankingValidationAdapter,
)
from src.research.statistics.validation.pipeline_runner import (
    StatisticalValidationPipelineRunner,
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
        columns=STATISTICAL_VALIDATION_OBSERVATION_COLUMNS,
    )


def build_candidate_parser() -> Callable[
    [str],
    dict[str, str],
]:
    return InteractionExpander.parse_candidate


def build_candidate_filter() -> CandidateFilter:
    return CandidateFilter()


def build_validation_adapter() -> RankingValidationAdapter:
    return RankingValidationAdapter()


def build_batch_fdr_validator() -> BatchFDRValidator:
    return BatchFDRValidator()


def build_report_builder() -> ValidatedEdgeReportBuilder:
    return ValidatedEdgeReportBuilder()


def collect_candidate_outcomes(
    candidate: str,
    repository,
    candidate_parser,
    candidate_filter,
) -> pd.Series:
    filters = candidate_parser(
        candidate,
    )

    outcome_chunks: list[pd.Series] = []

    for _, observations in repository.iter_years():
        filtered = candidate_filter.apply(
            observations,
            filters,
        )

        if filtered.empty:
            continue

        outcome_chunks.append(
            filtered["outcome_value"].copy()
        )

    if not outcome_chunks:
        return pd.Series(
            dtype=float,
            name="outcome_value",
        )

    return pd.concat(
        outcome_chunks,
        ignore_index=True,
    ).rename(
        "outcome_value"
    )


def validate_ranked_candidates(
    ranking: pd.DataFrame,
    repository,
    candidate_parser,
    candidate_filter,
    validation_adapter,
) -> pd.DataFrame:
    rows: list[dict[str, object]] = []

    for candidate in ranking["candidate"]:
        outcomes = collect_candidate_outcomes(
            candidate=candidate,
            repository=repository,
            candidate_parser=candidate_parser,
            candidate_filter=candidate_filter,
        )

        result = validation_adapter.validate_candidate(
            candidate=candidate,
            outcomes=outcomes,
        )

        rows.append(
            {
                "candidate": result.candidate,
                "sample_size": result.sample_size,
                "mean_return": result.mean_return,
                "effect_size": result.effect_size,
                "p_value": result.p_value,
                "adjusted_p_value": result.adjusted_p_value,
                "is_significant": result.is_significant,
                "methods_applied": result.methods_applied,
            }
        )

    return pd.DataFrame(
        rows,
    )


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


def main() -> None:
    ranking = load_candidate_ranking(
        RANKING_INPUT_PATH,
    )

    repository = build_observation_repository()
    candidate_parser = build_candidate_parser()
    candidate_filter = build_candidate_filter()
    validation_adapter = build_validation_adapter()
    batch_fdr_validator = build_batch_fdr_validator()
    report_builder = build_report_builder()

    validation_results = run_validation_pipeline(
        ranking=ranking,
        repository=repository,
    )

    report = build_validated_edge_report(
        ranking=ranking,
        validation_results=validation_results,
        batch_fdr_validator=batch_fdr_validator,
        report_builder=report_builder,
    )

    export_validated_edge_report(
        report=report,
        output_path=VALIDATED_EDGE_REPORT_OUTPUT_PATH,
    )


if __name__ == "__main__":
    main()
