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


from src.research.analysis.refinement_property_dominance_audit import (  # noqa: E402
    RefinementPropertyDominanceAudit,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_property_registry.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "refinement_property_dominance_audit.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    source = pd.read_csv(
        input_path
    )

    audit = RefinementPropertyDominanceAudit()

    result = audit.build(
        source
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
        "Refinement property dominance audit generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Comparisons: {len(result)}"
    )


if __name__ == "__main__":
    main()
