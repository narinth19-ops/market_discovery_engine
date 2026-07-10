from __future__ import annotations

import argparse
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.research.candidate.expansion_evaluator import (
    ExpansionEvaluator,
    ExpansionEvaluatorConfig,
)


DEFAULT_EXPANSIONS_PATH = Path(
    "results/candidate_expansion.csv"
)

DEFAULT_OBSERVATIONS_PATH = Path(
    "results/signal_observations.csv"
)

DEFAULT_OUTPUT_PATH = Path(
    "results/candidate_expansion_evaluation.csv"
)


def run(
    expansions_path: Path | str = DEFAULT_EXPANSIONS_PATH,
    observations_path: Path | str = DEFAULT_OBSERVATIONS_PATH,
    output_path: Path | str = DEFAULT_OUTPUT_PATH,
    min_samples: int = 1,
) -> pd.DataFrame:
    expansions = pd.read_csv(expansions_path)
    observations = pd.read_csv(observations_path)

    evaluator = ExpansionEvaluator(
        ExpansionEvaluatorConfig(
            min_samples=min_samples,
        )
    )

    result = evaluator.evaluate(
        observations=observations,
        expansions=expansions,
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Run four-way expansion discovery."
        )
    )

    parser.add_argument(
        "--expansions",
        type=Path,
        default=DEFAULT_EXPANSIONS_PATH,
    )

    parser.add_argument(
        "--observations",
        type=Path,
        default=DEFAULT_OBSERVATIONS_PATH,
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
    )

    parser.add_argument(
        "--min-samples",
        type=int,
        default=1,
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    run(
        expansions_path=args.expansions,
        observations_path=args.observations,
        output_path=args.output,
        min_samples=args.min_samples,
    )


if __name__ == "__main__":
    main()
