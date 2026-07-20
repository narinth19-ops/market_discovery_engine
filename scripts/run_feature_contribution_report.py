from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(
    __file__
).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )

import pandas as pd

from src.research.reporting.feature_contribution_report import (
    FeatureContributionReportBuilder,
)


DEFAULT_STABILITY_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_stability.csv"
)

DEFAULT_SURVIVAL_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_report.csv"
)

DEFAULT_VALIDATED_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_report.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "feature_contribution_report.csv"
)


def run(
    *,
    stability_path: str | Path = DEFAULT_STABILITY_PATH,
    survival_path: str | Path = DEFAULT_SURVIVAL_PATH,
    validated_path: str | Path = DEFAULT_VALIDATED_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
    minimum_candidate_count: int = 5,
    alpha_validated_ratio: float = 0.50,
    alpha_effect_size: float = 0.03,
    stability_threshold: float = 0.75,
    builder=None,
) -> pd.DataFrame:
    stability_path = Path(
        stability_path
    )

    survival_path = Path(
        survival_path
    )

    validated_path = Path(
        validated_path
    )

    output_path = Path(
        output_path
    )

    stability = pd.read_csv(
        stability_path
    )

    survival = pd.read_csv(
        survival_path
    ).rename(
        columns={
            "mean_profit_factor": "avg_profit_factor",
        }
    )

    validated = pd.read_csv(
        validated_path
    )

    if builder is None:
        builder = (
            FeatureContributionReportBuilder(
                minimum_candidate_count=(
                    minimum_candidate_count
                ),
                alpha_validated_ratio=(
                    alpha_validated_ratio
                ),
                alpha_effect_size=(
                    alpha_effect_size
                ),
                stability_threshold=(
                    stability_threshold
                ),
            )
        )

    result = builder.build(
        stability=stability,
        survival=survival,
        validated=validated,
    )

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
    result = run()

    print(
        "Feature contribution report generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Rows: {len(result)}"
    )

    if not result.empty:
        print()
        print(
            result[
                [
                    "feature_family",
                    "feature_value",
                    "candidate_count",
                    "validated_count",
                    "validated_ratio",
                    "mean_effect_size",
                    "mean_stability_score",
                    "dominance_score",
                    "classification",
                ]
            ]
            .head(30)
            .to_string(
                index=False
            )
        )


if __name__ == "__main__":
    main()
