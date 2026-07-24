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


from src.research.analysis.canonical_property_attribution import (  # noqa: E402
    CanonicalPropertyAttribution,
)


DEFAULT_FEATURE_PATH = (
    PROJECT_ROOT
    / "results"
    / "feature_contribution_report.csv"
)

DEFAULT_ABLATION_PATH = (
    PROJECT_ROOT
    / "results"
    / "core_edge_ablation_summary.csv"
)

DEFAULT_INTERACTION_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_interaction_contribution.csv"
)

DEFAULT_TRIPLE_INTERACTION_PATH = (
    PROJECT_ROOT
    / "results"
    / "validated_edge_triple_interaction_contribution.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_property_attribution.csv"
)


def run(
    *,
    feature_path: str | Path = DEFAULT_FEATURE_PATH,
    ablation_path: str | Path = DEFAULT_ABLATION_PATH,
    interaction_path: str | Path = DEFAULT_INTERACTION_PATH,
    triple_interaction_path: str | Path = DEFAULT_TRIPLE_INTERACTION_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:

    feature_contribution = pd.read_csv(
        feature_path
    )

    ablation = pd.read_csv(
        ablation_path
    )

    interaction = None

    if Path(interaction_path).exists():
        interaction = pd.read_csv(
            interaction_path
        )

    triple_interaction = None

    if Path(triple_interaction_path).exists():
        triple_interaction = pd.read_csv(
            triple_interaction_path
        )

    analyzer = CanonicalPropertyAttribution()

    result = analyzer.build(
        feature_contribution=feature_contribution,
        ablation=ablation,
        interaction=interaction,
        triple_interaction=triple_interaction,
    )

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
        "Canonical property attribution generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Properties: {len(result)}"
    )


if __name__ == "__main__":
    main()
