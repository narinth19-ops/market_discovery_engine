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


from src.research.analysis.expansion_incremental_analyzer import (  # noqa: E402
    ExpansionIncrementalAnalyzer,
)


DEFAULT_EXPANSION_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion.csv"
)

DEFAULT_WALK_FORWARD_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_walk_forward.csv"
)

DEFAULT_STABILITY_PATH = (
    PROJECT_ROOT
    / "results"
    / "candidate_expansion_stability.csv"
)

DEFAULT_OUTPUT_PATH = (
    PROJECT_ROOT
    / "results"
    / "expansion_incremental_analysis.csv"
)


def _read_csv(
    path: str | Path,
) -> pd.DataFrame:
    resolved = Path(path)

    if not resolved.exists():
        raise FileNotFoundError(
            f"Input file does not exist: {resolved}"
        )

    if not resolved.is_file():
        raise ValueError(
            f"Input path must be a file: {resolved}"
        )

    return pd.read_csv(
        resolved
    )


def run(
    *,
    expansion_path: str | Path = DEFAULT_EXPANSION_PATH,
    walk_forward_path: str | Path = DEFAULT_WALK_FORWARD_PATH,
    stability_path: str | Path = DEFAULT_STABILITY_PATH,
    output_path: str | Path = DEFAULT_OUTPUT_PATH,
) -> pd.DataFrame:
    expansion = _read_csv(
        expansion_path
    )

    walk_forward = _read_csv(
        walk_forward_path
    )

    stability = _read_csv(
        stability_path
    )

    analyzer = ExpansionIncrementalAnalyzer()

    result = analyzer.analyze(
        expansion_candidates=expansion,
        walk_forward=walk_forward,
        stability=stability,
    )

    resolved_output = Path(
        output_path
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
        "Expansion incremental analysis generated:"
    )
    print(
        DEFAULT_OUTPUT_PATH
    )
    print(
        f"Candidates: {len(result)}"
    )


if __name__ == "__main__":
    main()
