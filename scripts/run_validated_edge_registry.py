from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


from src.research.analysis.canonical_pattern_selector import (
    CanonicalPatternSelector,
)
from src.research.analysis.edge_cluster_builder import (
    EdgeClusterBuilder,
)
from src.research.analysis.pattern_dominance_analyzer import (
    PatternDominanceAnalyzer,
)
from src.research.analysis.validated_edge_pattern_analyzer import (
    ValidatedEdgePatternAnalyzer,
)
from src.research.analysis.validated_edge_pattern_ranker import (
    ValidatedEdgePatternRanker,
)
from src.research.analysis.validated_edge_robustness_ranker import (
    ValidatedEdgeRobustnessRanker,
)
from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)
from src.research.candidate.defaults import (
    signal_filters_to_base_filters,
)
from src.research.reporting.validated_edge_registry_builder import (
    ValidatedEdgeRegistryBuilder,
)
from src.research.scoring.validated_edge_selection_policy import (
    ValidatedEdgeSelectionPolicy,
)
from src.research.scoring.validated_edge_selection_summary_builder import (
    ValidatedEdgeSelectionSummaryBuilder,
)


DEFAULT_CANDIDATE_CONFIG_PATH = (
    PROJECT_ROOT
    / "configs"
    / "research"
    / "candidate_discovery.yaml"
)

DEFAULT_RANKING_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_discovery_ranking.csv"
)

DEFAULT_VALIDATION_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_report.csv"
)

DEFAULT_FORWARD_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_discovery_forward_report.csv"
)

DEFAULT_STABILITY_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_stability.csv"
)

DEFAULT_SURVIVAL_PATH = (
    PROJECT_ROOT
    / "results"
    / "interaction_survival_report.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_registry.csv"
)

DEFAULT_SELECTION_REPORT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_selection_report.csv"
)

DEFAULT_SELECTION_SUMMARY_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_selection_summary.csv"
)

DEFAULT_FAILURE_SUMMARY_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_failure_summary.csv"
)

DEFAULT_PATTERN_SUMMARY_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_pattern_summary.csv"
)

DEFAULT_PATTERN_RANKING_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_pattern_ranking.csv"
)

DEFAULT_PATTERN_DOMINANCE_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_pattern_dominance.csv"
)

DEFAULT_CANONICAL_PATTERN_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_canonical_patterns.csv"
)

DEFAULT_EDGE_CLUSTER_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_clusters.csv"
)

DEFAULT_ROBUSTNESS_RANKING_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_robustness_ranking.csv"
)


def _read_csv(
    path: str | Path,
) -> pd.DataFrame:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(
            path
        )

    return pd.read_csv(
        path
    )


def run(
    *,
    candidate_config_path: str | Path = (
        DEFAULT_CANDIDATE_CONFIG_PATH
    ),
    ranking_path: str | Path = DEFAULT_RANKING_PATH,
    validation_path: str | Path = DEFAULT_VALIDATION_PATH,
    forward_path: str | Path = DEFAULT_FORWARD_PATH,
    stability_path: str | Path = DEFAULT_STABILITY_PATH,
    survival_path: str | Path = DEFAULT_SURVIVAL_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    selection_report_output_path: str | Path = (
        DEFAULT_SELECTION_REPORT_OUTPUT_PATH
    ),
    selection_summary_output_path: str | Path = (
        DEFAULT_SELECTION_SUMMARY_OUTPUT_PATH
    ),
    failure_summary_output_path: str | Path = (
        DEFAULT_FAILURE_SUMMARY_OUTPUT_PATH
    ),
    pattern_summary_output_path: str | Path = (
        DEFAULT_PATTERN_SUMMARY_OUTPUT_PATH
    ),
    pattern_ranking_output_path: str | Path = (
        DEFAULT_PATTERN_RANKING_OUTPUT_PATH
    ),
    pattern_dominance_output_path: str | Path = (
        DEFAULT_PATTERN_DOMINANCE_OUTPUT_PATH
    ),
    canonical_pattern_output_path: str | Path = (
        DEFAULT_CANONICAL_PATTERN_OUTPUT_PATH
    ),
    edge_cluster_output_path: str | Path = (
        DEFAULT_EDGE_CLUSTER_OUTPUT_PATH
    ),
    robustness_ranking_output_path: str | Path = (
        DEFAULT_ROBUSTNESS_RANKING_OUTPUT_PATH
    ),
    builder: ValidatedEdgeRegistryBuilder | None = None,
    selection_policy: ValidatedEdgeSelectionPolicy | None = None,
    summary_builder: (
        ValidatedEdgeSelectionSummaryBuilder
        | None
    ) = None,
    pattern_analyzer: (
        ValidatedEdgePatternAnalyzer
        | None
    ) = None,
    pattern_ranker: (
        ValidatedEdgePatternRanker
        | None
    ) = None,
    pattern_dominance_analyzer: (
        PatternDominanceAnalyzer
        | None
    ) = None,
    canonical_pattern_selector: (
        CanonicalPatternSelector
        | None
    ) = None,
    edge_cluster_builder: (
        EdgeClusterBuilder
        | None
    ) = None,
    robustness_ranker: (
        ValidatedEdgeRobustnessRanker
        | None
    ) = None,
) -> pd.DataFrame:
    candidate_config = (
        CandidateDiscoveryConfigLoader().load(
            candidate_config_path
        )
    )

    base_filters = signal_filters_to_base_filters(
        candidate_config.signal_filters
    )

    output_path = Path(
        output_path
    )

    selection_report_output_path = Path(
        selection_report_output_path
    )

    selection_summary_output_path = Path(
        selection_summary_output_path
    )

    failure_summary_output_path = Path(
        failure_summary_output_path
    )

    pattern_summary_output_path = Path(
        pattern_summary_output_path
    )

    pattern_ranking_output_path = Path(
        pattern_ranking_output_path
    )

    pattern_dominance_output_path = Path(
        pattern_dominance_output_path
    )

    canonical_pattern_output_path = Path(
        canonical_pattern_output_path
    )

    edge_cluster_output_path = Path(
        edge_cluster_output_path
    )

    robustness_ranking_output_path = Path(
        robustness_ranking_output_path
    )

    merged = (
        builder
        or ValidatedEdgeRegistryBuilder()
    ).build(
        ranking=_read_csv(
            ranking_path
        ),
        validation=_read_csv(
            validation_path
        ),
        forward=_read_csv(
            forward_path
        ),
        stability=_read_csv(
            stability_path
        ),
        survival=_read_csv(
            survival_path
        ),
    )

    policy = (
        selection_policy
        or ValidatedEdgeSelectionPolicy()
    )

    selection_report = policy.evaluate(
        merged
    )

    summaries = (
        summary_builder
        or ValidatedEdgeSelectionSummaryBuilder()
    )

    selection_summary = (
        summaries.build_selection_summary(
            selection_report
        )
    )

    failure_summary = (
        summaries.build_failure_summary(
            selection_report
        )
    )

    pattern_summary = (
        pattern_analyzer
        or ValidatedEdgePatternAnalyzer()
    ).analyze(
        selection_report
    )

    pattern_ranking = (
        pattern_ranker
        or ValidatedEdgePatternRanker()
    ).rank(
        pattern_summary=pattern_summary,
        selection_report=selection_report,
    )

    pattern_dominance = (
        pattern_dominance_analyzer
        or PatternDominanceAnalyzer(
            base_filters=base_filters,
        )
    ).analyze(
        pattern_ranking
    )

    canonical_patterns = (
        canonical_pattern_selector
        or CanonicalPatternSelector(
            base_filters=base_filters,
        )
    ).select(
        pattern_ranking=pattern_ranking,
        pattern_dominance=pattern_dominance,
    )

    edge_clusters = (
        edge_cluster_builder
        or EdgeClusterBuilder()
    ).build(
        canonical_patterns
    )

    result = (
        selection_report.loc[
            selection_report["selected"],
            list(merged.columns),
        ]
        .reset_index(
            drop=True
        )
    )

    robustness_ranking = (
        robustness_ranker
        or ValidatedEdgeRobustnessRanker()
    ).rank(
        result
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        output_path,
        index=False,
    )

    selection_report_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    selection_report.to_csv(
        selection_report_output_path,
        index=False,
    )

    selection_summary_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    selection_summary.to_csv(
        selection_summary_output_path,
        index=False,
    )

    failure_summary_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    failure_summary.to_csv(
        failure_summary_output_path,
        index=False,
    )

    pattern_summary_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    pattern_summary.to_csv(
        pattern_summary_output_path,
        index=False,
    )

    pattern_ranking_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    pattern_ranking.to_csv(
        pattern_ranking_output_path,
        index=False,
    )

    pattern_dominance_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    pattern_dominance.to_csv(
        pattern_dominance_output_path,
        index=False,
    )

    canonical_pattern_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    canonical_patterns.to_csv(
        canonical_pattern_output_path,
        index=False,
    )

    edge_cluster_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    edge_clusters.to_csv(
        edge_cluster_output_path,
        index=False,
    )

    robustness_ranking_output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    robustness_ranking.to_csv(
        robustness_ranking_output_path,
        index=False,
    )

    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Build the reproducible validated "
            "edge registry."
        )
    )

    parser.add_argument(
        "--candidate-config",
        type=Path,
        default=DEFAULT_CANDIDATE_CONFIG_PATH,
    )

    parser.add_argument(
        "--ranking",
        type=Path,
        default=DEFAULT_RANKING_PATH,
    )

    parser.add_argument(
        "--validation",
        type=Path,
        default=DEFAULT_VALIDATION_PATH,
    )

    parser.add_argument(
        "--forward",
        type=Path,
        default=DEFAULT_FORWARD_PATH,
    )

    parser.add_argument(
        "--stability",
        type=Path,
        default=DEFAULT_STABILITY_PATH,
    )

    parser.add_argument(
        "--survival",
        type=Path,
        default=DEFAULT_SURVIVAL_PATH,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
    )

    parser.add_argument(
        "--selection-report-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--selection-summary-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--failure-summary-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--pattern-summary-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--pattern-ranking-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--pattern-dominance-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--canonical-pattern-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--edge-cluster-output",
        type=Path,
        default=None,
    )

    parser.add_argument(
        "--robustness-ranking-output",
        type=Path,
        default=None,
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()

    output_parent = args.output.parent

    selection_report_output = (
        args.selection_report_output
        or (
            output_parent
            / DEFAULT_SELECTION_REPORT_OUTPUT_PATH.name
        )
    )

    selection_summary_output = (
        args.selection_summary_output
        or (
            output_parent
            / DEFAULT_SELECTION_SUMMARY_OUTPUT_PATH.name
        )
    )

    failure_summary_output = (
        args.failure_summary_output
        or (
            output_parent
            / DEFAULT_FAILURE_SUMMARY_OUTPUT_PATH.name
        )
    )

    pattern_summary_output = (
        args.pattern_summary_output
        or (
            output_parent
            / DEFAULT_PATTERN_SUMMARY_OUTPUT_PATH.name
        )
    )

    pattern_ranking_output = (
        args.pattern_ranking_output
        or (
            output_parent
            / DEFAULT_PATTERN_RANKING_OUTPUT_PATH.name
        )
    )

    pattern_dominance_output = (
        args.pattern_dominance_output
        or (
            output_parent
            / DEFAULT_PATTERN_DOMINANCE_OUTPUT_PATH.name
        )
    )

    canonical_pattern_output = (
        args.canonical_pattern_output
        or (
            output_parent
            / DEFAULT_CANONICAL_PATTERN_OUTPUT_PATH.name
        )
    )

    edge_cluster_output = (
        args.edge_cluster_output
        or (
            output_parent
            / DEFAULT_EDGE_CLUSTER_OUTPUT_PATH.name
        )
    )

    robustness_ranking_output = (
        args.robustness_ranking_output
        or (
            output_parent
            / DEFAULT_ROBUSTNESS_RANKING_OUTPUT_PATH.name
        )
    )

    result = run(
        candidate_config_path=(
            args.candidate_config
        ),
        ranking_path=args.ranking,
        validation_path=args.validation,
        forward_path=args.forward,
        stability_path=args.stability,
        survival_path=args.survival,
        output_path=args.output,
        selection_report_output_path=(
            selection_report_output
        ),
        selection_summary_output_path=(
            selection_summary_output
        ),
        failure_summary_output_path=(
            failure_summary_output
        ),
        pattern_summary_output_path=(
            pattern_summary_output
        ),
        pattern_ranking_output_path=(
            pattern_ranking_output
        ),
        pattern_dominance_output_path=(
            pattern_dominance_output
        ),
        canonical_pattern_output_path=(
            canonical_pattern_output
        ),
        edge_cluster_output_path=(
            edge_cluster_output
        ),
        robustness_ranking_output_path=(
            robustness_ranking_output
        ),
    )

    print(
        "Validated edge registry generated:"
    )
    print(
        args.output
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
