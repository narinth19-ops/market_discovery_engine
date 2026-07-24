from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(
        0,
        str(PROJECT_ROOT),
    )


DEFAULT_HIERARCHY_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_hierarchy.csv"
)

DEFAULT_FAMILY_RANKING_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_ranking.csv"
)

DEFAULT_ROBUSTNESS_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_family_robustness_ranking.csv"
)

DEFAULT_DOMINANCE_PATH = (
    PROJECT_ROOT
    / "results"
    / "expansion_dominance_summary.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_research_summary.csv"
)


OUTPUT_COLUMNS = [
    "family_id",
    "candidate",
    "base_candidate",
    "added_dimension",
    "added_value",
    "return_gain",
    "incremental_edge_score",
    "expansion_stability_score",
    "family_rank",
    "family_score",
    "robustness_rank",
    "mean_yearly_r",
    "positive_year_ratio",
    "worst_year_r",
    "mean_profit_factor",
    "mean_trades_per_year",
    "total_candidates",
    "canonical_candidates",
    "dominated_candidates",
    "canonical_ratio",
]


def run(
    *,
    hierarchy_path: str | Path = DEFAULT_HIERARCHY_PATH,
    family_ranking_path: str | Path = DEFAULT_FAMILY_RANKING_PATH,
    robustness_path: str | Path = DEFAULT_ROBUSTNESS_PATH,
    dominance_path: str | Path = DEFAULT_DOMINANCE_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    hierarchy = pd.read_csv(
        hierarchy_path
    )

    family_ranking = pd.read_csv(
        family_ranking_path
    )

    robustness = pd.read_csv(
        robustness_path
    )

    dominance = pd.read_csv(
        dominance_path
    )

    robustness = robustness.rename(
        columns={
            "family_rank": "robustness_rank",
        }
    )

    result = hierarchy.copy()

    result = result.merge(
        family_ranking,
        on=[
            "added_dimension",
            "added_value",
        ],
        how="left",
        validate="many_to_one",
    )

    result = result.merge(
        robustness[
            [
                "family_id",
                "robustness_rank",
                "mean_yearly_r",
                "positive_year_ratio",
                "worst_year_r",
                "mean_profit_factor",
                "mean_trades_per_year",
            ]
        ],
        on="family_id",
        how="left",
        suffixes=(
            "",
            "_robustness",
        ),
        validate="one_to_one",
    )

    dominance_row = dominance.iloc[0]

    for column in [
        "total_candidates",
        "canonical_candidates",
        "dominated_candidates",
        "canonical_ratio",
    ]:
        result[column] = dominance_row[column]

    result = result.rename(
        columns={
            "child_pattern": "candidate",
            "parent_pattern": "base_candidate",
        }
    )

    result = result.loc[
        :,
        OUTPUT_COLUMNS,
    ]

    output_path = Path(
        output_path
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
        "Canonical edge research summary generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
