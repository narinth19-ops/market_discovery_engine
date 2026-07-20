from __future__ import annotations

from pathlib import Path
import sys
import argparse

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.reporting.interaction_expander import (
    InteractionExpander,
    InteractionExpansionConfig,
)

from src.research.candidate.config import (
    CandidateDiscoveryConfigLoader,
)

DEFAULT_CANDIDATE_STABILITY_PATH = Path(
    "results/candidate_stability.csv"
)

DEFAULT_THREE_WAY_SUMMARY_PATH = Path(
    "results/candidate_three_way_interactions.csv"
)

DEFAULT_OUTPUT_PATH = Path(
    "results/candidate_expansion.csv"
)

DEFAULT_CONFIG_PATH = Path(
    "configs/research/candidate_discovery.yaml"
)


def run(
    candidate_stability_path: Path | str = DEFAULT_CANDIDATE_STABILITY_PATH,
    three_way_summary_path: Path | str = DEFAULT_THREE_WAY_SUMMARY_PATH,
    output_path: Path | str = DEFAULT_OUTPUT_PATH,
    max_base_candidates: int = 50,
    config_path: Path | str = DEFAULT_CONFIG_PATH,
) -> pd.DataFrame:
    candidate_stability = pd.read_csv(candidate_stability_path)
    three_way_summary = pd.read_csv(three_way_summary_path)

    config = CandidateDiscoveryConfigLoader().load(
        config_path
    )

    dimension_universe = {
        key: tuple(
            str(value)
            for value in values
        )
        for key, values in config.dimensions.items()
    }

    expander = InteractionExpander(
        InteractionExpansionConfig(
            max_base_candidates=max_base_candidates,
        )
    )

    result = expander.expand(
        candidate_stability=candidate_stability,
        three_way_summary=three_way_summary,
        dimension_universe=dimension_universe,
    )

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        output_path,
        index=False,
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
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
    )

    parser.add_argument(
        "--max-base-candidates",
        type=int,
        default=50,
    )

    args = parser.parse_args()

    run(
        candidate_stability_path=args.candidate_stability,
        three_way_summary_path=args.three_way_summary,
        output_path=args.output,
        max_base_candidates=args.max_base_candidates,
    )


if __name__ == "__main__":
    main()
