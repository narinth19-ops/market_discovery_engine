from __future__ import annotations

import argparse
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.analysis.expansion_candidate_selector import (
    ExpansionCandidateSelector,
    ExpansionCandidateSelectorConfig,
)
from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)
from src.research.reporting.interaction_expander import (
    InteractionExpander,
    InteractionExpansionConfig,
)


DEFAULT_CANDIDATE_STABILITY_PATH = Path(
    "results/candidate_stability.csv"
)

DEFAULT_THREE_WAY_SUMMARY_PATH = Path(
    "results/candidate_three_way_interactions.csv"
)

DEFAULT_REGISTRY_PATH = Path(
    "results/validated_edge_registry.csv"
)

DEFAULT_CANONICAL_PATTERNS_PATH = Path(
    "results/validated_edge_canonical_patterns.csv"
)

DEFAULT_CLUSTERS_PATH = Path(
    "results/validated_edge_clusters.csv"
)

DEFAULT_FEATURE_CONTRIBUTION_PATH = Path(
    "results/validated_edge_feature_contribution.csv"
)

DEFAULT_ROBUSTNESS_RANKING_PATH = Path(
    "results/validated_edge_robustness_ranking.csv"
)

DEFAULT_PROPOSALS_OUTPUT_PATH = Path(
    "results/expansion_candidate_proposals.csv"
)

DEFAULT_OUTPUT_PATH = Path(
    "results/candidate_expansion.csv"
)

DEFAULT_CONFIG_PATH = Path(
    "configs/research/candidate_discovery.yaml"
)


def _load_dimension_universe(
    config_path: Path | str,
) -> dict[str, tuple[str, ...]]:
    config = CandidateDiscoveryConfigLoader().load(
        config_path
    )

    return {
        key: tuple(
            str(value)
            for value in values
        )
        for key, values in config.dimensions.items()
    }


def _write_csv(
    frame: pd.DataFrame,
    path: Path | str,
) -> None:
    output_path = Path(path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    frame.to_csv(
        output_path,
        index=False,
    )


def run(
    candidate_stability_path: Path | str = (
        DEFAULT_CANDIDATE_STABILITY_PATH
    ),
    three_way_summary_path: Path | str = (
        DEFAULT_THREE_WAY_SUMMARY_PATH
    ),
    output_path: Path | str = DEFAULT_OUTPUT_PATH,
    max_base_candidates: int = 50,
    config_path: Path | str = DEFAULT_CONFIG_PATH,
    *,
    use_selector: bool = False,
    registry_path: Path | str = DEFAULT_REGISTRY_PATH,
    canonical_patterns_path: Path | str = (
        DEFAULT_CANONICAL_PATTERNS_PATH
    ),
    clusters_path: Path | str = DEFAULT_CLUSTERS_PATH,
    feature_contribution_path: Path | str = (
        DEFAULT_FEATURE_CONTRIBUTION_PATH
    ),
    robustness_ranking_path: Path | str = (
        DEFAULT_ROBUSTNESS_RANKING_PATH
    ),
    proposals_output_path: Path | str = (
        DEFAULT_PROPOSALS_OUTPUT_PATH
    ),
) -> pd.DataFrame:
    dimension_universe = _load_dimension_universe(
        config_path
    )

    expander = InteractionExpander(
        InteractionExpansionConfig(
            max_base_candidates=max_base_candidates,
        )
    )

    if use_selector:
        registry = pd.read_csv(
            registry_path
        )
        canonical_patterns = pd.read_csv(
            canonical_patterns_path
        )
        clusters = pd.read_csv(
            clusters_path
        )
        feature_contribution = pd.read_csv(
            feature_contribution_path
        )
        robustness_ranking = pd.read_csv(
            robustness_ranking_path
        )

        selector = ExpansionCandidateSelector(
            config=ExpansionCandidateSelectorConfig(
                max_parent_candidates=(
                    max_base_candidates
                ),
            )
        )

        proposals = selector.select(
            registry=registry,
            canonical_patterns=canonical_patterns,
            clusters=clusters,
            feature_contribution=feature_contribution,
            robustness_ranking=robustness_ranking,
            dimension_universe=dimension_universe,
        )

        _write_csv(
            proposals,
            proposals_output_path,
        )

        result = (
            expander.expand_selected_proposals(
                proposals=proposals,
            )
        )
    else:
        candidate_stability = pd.read_csv(
            candidate_stability_path
        )
        three_way_summary = pd.read_csv(
            three_way_summary_path
        )

        result = expander.expand(
            candidate_stability=candidate_stability,
            three_way_summary=three_way_summary,
            dimension_universe=dimension_universe,
        )

    _write_csv(
        result,
        output_path,
    )

    return result


def main() -> None:
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--candidate-stability",
        type=Path,
        default=DEFAULT_CANDIDATE_STABILITY_PATH,
    )

    parser.add_argument(
        "--three-way-summary",
        type=Path,
        default=DEFAULT_THREE_WAY_SUMMARY_PATH,
    )

    parser.add_argument(
        "--registry",
        type=Path,
        default=DEFAULT_REGISTRY_PATH,
    )

    parser.add_argument(
        "--canonical-patterns",
        type=Path,
        default=DEFAULT_CANONICAL_PATTERNS_PATH,
    )

    parser.add_argument(
        "--clusters",
        type=Path,
        default=DEFAULT_CLUSTERS_PATH,
    )

    parser.add_argument(
        "--feature-contribution",
        type=Path,
        default=DEFAULT_FEATURE_CONTRIBUTION_PATH,
    )

    parser.add_argument(
        "--robustness-ranking",
        type=Path,
        default=DEFAULT_ROBUSTNESS_RANKING_PATH,
    )

    parser.add_argument(
        "--proposals-output",
        type=Path,
        default=DEFAULT_PROPOSALS_OUTPUT_PATH,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
    )

    parser.add_argument(
        "--max-base-candidates",
        type=int,
        default=50,
    )

    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
    )

    parser.add_argument(
        "--use-selector",
        action="store_true",
    )

    args = parser.parse_args()

    run(
        candidate_stability_path=(
            args.candidate_stability
        ),
        three_way_summary_path=(
            args.three_way_summary
        ),
        registry_path=args.registry,
        canonical_patterns_path=(
            args.canonical_patterns
        ),
        clusters_path=args.clusters,
        feature_contribution_path=(
            args.feature_contribution
        ),
        robustness_ranking_path=(
            args.robustness_ranking
        ),
        proposals_output_path=(
            args.proposals_output
        ),
        output_path=args.output,
        max_base_candidates=(
            args.max_base_candidates
        ),
        config_path=args.config,
        use_selector=args.use_selector,
    )


if __name__ == "__main__":
    main()
