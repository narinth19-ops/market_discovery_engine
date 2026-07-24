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


from src.research.analysis.canonical_edge_representative_registry import (  # noqa: E402
    CanonicalEdgeRepresentativeRegistry,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_research_summary.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "canonical_edge_representative_registry.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    input_path = Path(input_path)
    output_path = Path(output_path)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {input_path}"
        )

    source = pd.read_csv(
        input_path
    )

    result = (
        CanonicalEdgeRepresentativeRegistry()
        .build(source)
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
        "Canonical edge representative registry generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Rows: {len(result)}"
    )


if __name__ == "__main__":
    main()
