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


from src.research.robustness.edge_stability import (  # noqa: E402
    EdgeStabilityValidator,
)


DEFAULT_INPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_discovery_walk_forward.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "edge_stability.csv"
)


def run(
    *,
    input_path: str | Path = DEFAULT_INPUT_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:

    resolved_input = Path(input_path)
    resolved_output = Path(output_path)

    if not resolved_input.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {resolved_input}"
        )

    source = pd.read_csv(
        resolved_input
    )

    validator = EdgeStabilityValidator()

    result = validator.validate(
        source
    )

    resolved_output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    result.to_csv(
        resolved_output,
        index=False,
    )

    return result


def main() -> None:

    result = run()

    print(
        "Edge stability report generated:"
    )

    print(
        DEFAULT_OUTPUT_PATH
    )

    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
